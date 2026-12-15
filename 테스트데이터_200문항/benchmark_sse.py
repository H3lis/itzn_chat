"""Paired SSE latency comparison under the current and reconstructed settings."""

import argparse
import json
import random
import shutil
import socket
import threading
import time
from dataclasses import replace
from pathlib import Path

from run_paper_eval import load_items


class DisabledCache(dict):
    def __setitem__(self, key, value):
        pass


def observe(url, question):
    import requests

    start = time.perf_counter()
    first_progress = first_response = None
    event = terminal = None
    route = None
    with requests.post(url, json={"message": question}, stream=True, timeout=(5, 120)) as response:
        response.raise_for_status()
        response.encoding = "utf-8"
        for line in response.iter_lines(chunk_size=1, decode_unicode=True):
            if line.startswith("event: "):
                event = line[7:]
            elif event and line.startswith("data: "):
                elapsed = time.perf_counter() - start
                if event == "progress" and first_progress is None:
                    first_progress = elapsed
                if event in ("final", "clarify", "error"):
                    terminal = event
                    data = json.loads(line[6:])
                    route = data.get("route") or (data.get("source_meta") or {}).get("type")
                    if event != "error" and (data.get("answer") or data.get("final_answer") or data.get("candidates")):
                        first_response = elapsed
                event = None
    return {"first_progress_s": first_progress, "first_response_s": first_response,
            "completed_s": time.perf_counter() - start, "event": terminal, "route": route}


def main():
    import uvicorn
    from chatbot_demo_v2.app.dependencies import build_context
    from chatbot_demo_v2.app.main import create_app
    from chatbot_demo_v2.config.settings import load_settings

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--repeat", type=int, default=5)
    parser.add_argument("--repeat-start", type=int, default=0)
    parser.add_argument("--size-per-type", type=int, default=10)
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    settings = load_settings()
    if settings.rag_backend != "gemini" or settings.web_search_enabled or settings.clarify_enabled:
        raise ValueError("Use Gemini with web search and clarification disabled for this protocol")

    rng = random.Random(20261215)
    corpus = load_items("manual_rag_100.jsonl")
    groups = sorted({row["content_type"] for row in corpus})
    items = [item for key in groups for item in rng.sample([r for r in corpus if r["content_type"] == key], args.size_per_type)]
    servers = []
    try:
        for name, throttle in (("before_reconstructed", 3.2), ("current", 0.5)):
            folder = args.out.parent / name
            folder.mkdir(exist_ok=True)
            for filename in ("faq.json", "scenarios.json", "faq_embeddings.json", "faq_doc_links.json", "doc_policy.json"):
                source = settings.data_dir / filename
                if source.is_file():
                    shutil.copy2(source, folder / filename)
            ctx = build_context(replace(settings, data_dir=folder, evidence_root=folder / "evidence", rag_cache_ttl_s=0))
            ctx.rag_adapter.warm_up(deep=False)
            backend = ctx.rag_adapter._engine.backend
            backend._min_interval = throttle
            if name == "before_reconstructed":
                ctx.matcher._score_cache = DisabledCache()
            listener = socket.socket()
            listener.bind(("127.0.0.1", 0))
            port = listener.getsockname()[1]
            server = uvicorn.Server(uvicorn.Config(create_app(ctx), lifespan="off", access_log=False, log_level="error"))
            worker = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
            worker.start()
            servers.append((name, server, worker, ctx, backend, f"http://127.0.0.1:{port}/api/chat/stream"))
            for _ in range(100):
                if server.started:
                    break
                time.sleep(0.05)
            else:
                raise RuntimeError("Benchmark SSE server could not start")

        known = set()
        if args.out.exists():
            known = {(r["id"], r["repeat"], r["arm"]) for r in map(json.loads, args.out.read_text(encoding="utf-8").splitlines()) if r.get("event") == "final"}
        with args.out.open("a", encoding="utf-8") as out:
            for repeat in range(args.repeat_start + args.repeat):
                order = rng.sample(items, len(items))
                if repeat < args.repeat_start:
                    continue
                for offset, item in enumerate(order):
                    arms = servers if (offset + repeat) % 2 == 0 else list(reversed(servers))
                    for name, _, _, ctx, backend, url in arms:
                        if (item["id"], repeat, name) in known:
                            continue
                        if name == "current":
                            ctx.matcher._score_cache.clear()  # Cold between turns, warm within each turn.
                        type(backend)._last_call_ts = 0  # No preceding-request throttle carryover.
                        row = {"id": item["id"], "repeat": repeat, "arm": name}
                        try:
                            row.update(observe(url, item["question"]))
                        except Exception as error:
                            row["error"] = type(error).__name__
                        out.write(json.dumps(row) + "\n")
                        out.flush()
                        print(row, flush=True)
    finally:
        for _, server, worker, ctx, _, _ in servers:
            server.should_exit = True
            worker.join(timeout=5)
            ctx.history_worker.drain_and_stop()
            ctx.audit_service.stop()


if __name__ == "__main__":
    main()
