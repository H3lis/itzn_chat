"""Replay the archived RAG retrieval stages against the paper's 100 manual queries."""

import argparse
from collections import Counter
from functools import lru_cache
from hashlib import sha256
import json
import logging
import os
from pathlib import Path
import sys
import time


DATASET = Path(__file__).resolve().parent
ROOT = DATASET.parent
MANUAL_QUERY_SHA256 = "456de37982e759a46d65687ca2507641fb37677a6661cf8218398dce8a984e30"


def digest(path):
    with path.open("rb") as stream:
        return sha256(stream.read()).hexdigest()


def read_jsonl(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def append_result(path, row):
    with path.open("a", encoding="utf-8") as stream:
        stream.write(json.dumps(row, ensure_ascii=False) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version", choices=("test_1", "test_2"))
    parser.add_argument("--out", type=Path, required=True, help="Isolated run directory")
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--limit", type=int, default=100)
    parser.add_argument("--device", choices=("cuda", "cpu"), default="cuda")
    parser.add_argument("--ollama-port", type=int, default=11434, help="Loopback Ollama port")
    parser.add_argument("--ollama-timeout", type=int, default=1800, help="Per-call timeout in seconds")
    parser.add_argument("--release-chat-model", action="store_true", help="Unload the test_1 chat model after each call")
    parser.add_argument("--pdfplumber", action="store_true", help="Explicitly label a test_2 parser sensitivity run")
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    logging.getLogger("httpx").setLevel(logging.WARNING)
    if args.pdfplumber and args.version != "test_2":
        parser.error("--pdfplumber applies only to test_2")
    if args.release_chat_model and args.version != "test_1":
        parser.error("--release-chat-model applies only to test_1")
    if not 1 <= args.limit <= 100:
        parser.error("--limit must be between 1 and 100")
    if args.ollama_timeout <= 0:
        parser.error("--ollama-timeout must be positive")
    if not 1 <= args.ollama_port <= 65535:
        parser.error("--ollama-port must be between 1 and 65535")

    os.environ["OLLAMA_HOST"] = f"http://127.0.0.1:{args.ollama_port}"
    os.environ["ANONYMIZED_TELEMETRY"] = "false"
    source = ROOT / args.version
    sys.path.insert(0, str(source / "코드"))
    run_dir = args.out.resolve()
    run_dir.mkdir(parents=True, exist_ok=True)
    source_data = source / "사전데이터"
    documents = source_data / "데이터 카탈로그 작업 파일"
    raw_config = {
        "documents_dir": str(documents),
        "catalog_excel_path": str(source_data / "데이터카탈로그_DCAT_선정파일_RAG최적화.xlsx"),
        "output_dir": str(run_dir / "outputs"),
        "index_dir": str(run_dir / "index"),
        "cache_dir": str(run_dir / "cache"),
    }
    input_path = DATASET / "manual_rag_100.jsonl"
    if digest(input_path) != MANUAL_QUERY_SHA256:
        raise ValueError("The manual queries differ from the paper's 100-item evaluation set")
    gold = read_jsonl(input_path)
    current_pages = json.loads((ROOT / "chatbot_demo_v2/ragdata/index/page_store.json").read_text(encoding="utf-8"))
    current_names = {row["meta"]["document_name"]: row["meta"]["doc_slug"] for row in current_pages.values()}
    legacy_documents = {f.name: f for f in documents.rglob("*.pdf")}
    current_documents = {f.name: f for f in (ROOT / "chatbot_demo_v2/raw_data/documents").rglob("*.pdf")}
    if len(legacy_documents) != 13:
        raise ValueError(f"Expected 13 unique archived PDFs, found {len(legacy_documents)}")
    source_checks = {name: digest(file) == digest(current_documents[name]) if name in current_documents else None
                     for name, file in legacy_documents.items()}
    for item in gold:
        for page in item["evidence"]:
            mapped = current_names.get(page["document_name"])
            if mapped != page["document_id"]:
                raise ValueError(f"Current document ID mapping differs for {item['id']}")

    if args.version == "test_1":
        from argparse import Namespace
        from rag_catalog_experiment.__main__ import cmd_ingest
        from rag_catalog_experiment.config import load_config
        from rag_catalog_experiment.models import get_backend
        from rag_catalog_experiment.retrieval import run_retrieval
        from rag_catalog_experiment import metrics

        # The archived page ranker never reads PageRecord.tables_if_any. Avoid extracting this
        # unused field, keeping the PDF text, page classification and rendered pixels intact.
        import pdfplumber.page
        pdfplumber.page.Page.extract_tables = lambda self, *a, **kw: []
        if args.release_chat_model:
            raw_config["ollama_keep_alive"] = 0
        config = load_config(overrides=raw_config)
        if not (config.output_dir / "ingest_summary.json").is_file():
            cmd_ingest(Namespace(config=None, set=[f"{k}={v}" for k, v in raw_config.items()],
                                 mock=False, limit_docs=None, limit_pages=None, force=False,
                                 vlm_summary=False, visual_chunking=False))
        backend = get_backend(config)
        import ollama
        backend._ollama = ollama.Client(host=os.environ["OLLAMA_HOST"], timeout=args.ollama_timeout)
        embed = backend.embed

        @lru_cache(maxsize=4096)
        def vector(text, is_query):
            return embed([text], is_query=is_query)[0]

        def cached_embed(texts, *, is_query=False):
            return [vector(text, is_query) for text in texts]

        backend.embed = cached_embed  # Same model and inputs, only avoid repeated inference.

        def retrieve(question):
            session = metrics.RunMetrics(depth="pages")
            with metrics.run_metrics(session):
                result = run_retrieval(question, config, backend, mode="catalog", depth="pages")
            return result, session.to_dict()

    else:
        from rag2 import ingest, parse
        from rag2.config import load_config
        from rag2.models import get_backend
        from rag2.retrieve import run_retrieval

        mode = "pdfplumber" if args.pdfplumber else "mineru"
        config = load_config(overrides={**raw_config, "parser": mode, "mineru_device": args.device})
        backend = get_backend(config)
        import ollama
        backend._ollama = ollama.Client(host=os.environ["OLLAMA_HOST"], timeout=240)
        if not args.pdfplumber:
            from fast_langdetect.ft_detect import infer
            from rag2.parse_mineru import parse_pdf_mineru

            if os.name == "nt":
                # The FastText Windows wheel cannot open this model through a non-ASCII absolute path.
                path = Path(os.path.relpath(infer.LOCAL_SMALL_MODEL_PATH))
                if path.is_file() and str(path).isascii():
                    infer.LOCAL_SMALL_MODEL_PATH = path
            infer.load_model(low_memory=True)

            def strict_mineru(path, relpath, cfg):
                return parse_pdf_mineru(path, relpath, cfg)

            parse.parse_document = strict_mineru  # The legacy fallback must not silently change this arm.
        summary_file = config.output_dir / "ingest_summary.json"
        if not summary_file.is_file():
            ingest.run_ingest(config, backend)
        parser_counts = json.loads(summary_file.read_text(encoding="utf-8"))["parser_used_counts"]
        if parser_counts != {mode: 13}:
            raise ValueError(f"Expected 13 documents from {mode}, got {parser_counts}")

        def retrieve(question):
            return run_retrieval(question, config, backend), None

    observations = json.loads((config.output_dir / "ingest_summary.json").read_text(encoding="utf-8"))
    if observations["documents_parsed"] != 13 or observations["total_pages"] != 969:
        raise ValueError(f"Archived corpus mismatch: {observations}")
    comparison = {"version": args.version, "test2_pdfplumber": args.pdfplumber,
                  "test1_release_chat_model": args.release_chat_model if args.version == "test_1" else None,
                  "test1_extracted_unused_table_metadata": False if args.version == "test_1" else None,
                  "dataset_sha256": MANUAL_QUERY_SHA256, "corpus": observations,
                  "historical_pdf_byte_matches_current": source_checks,
                  "gold_items_without_archived_sources": [item["id"] for item in gold
                      if not any(page["document_name"] in legacy_documents for page in item["evidence"])]}
    (run_dir / "conditions.json").write_text(json.dumps(comparison, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.prepare_only:
        return

    scores = run_dir / "rank.jsonl"
    done = {row["id"] for row in read_jsonl(scores) if not row.get("error")} if scores.is_file() else set()
    for item in gold[: args.limit]:
        if item["id"] in done:
            continue
        start = time.perf_counter()
        row = {"id": item["id"], "type": item["content_type"]}
        expected = {(p["document_id"], p["page_number"]) for p in item["evidence"]}
        row["expected"] = sorted(expected)
        try:
            result, measure = retrieve(item["question"])
            # The legacy slugs use relative source paths. Translate by the verified document name.
            unique = dict.fromkeys((current_names.get(page["document_name"], page["document_name"]),
                                    int(page["page_number"])) for page in result.selected_pages)
            top_three = list(unique)[:3]
            row.update(pages=top_three, hit3=bool(expected.intersection(top_three)), metrics=measure)
        except Exception as error:
            row["error"] = f"{type(error).__name__}: {error}"
        row["seconds"] = round(time.perf_counter() - start, 3)
        append_result(scores, row)
        print(row["id"], row.get("error", row.get("hit3")), row["seconds"], flush=True)
        if row.get("error") and args.version == "test_1":
            raise RuntimeError(f"Stop the stateful replay at the first failed query: {row['id']}")
    rows = {row["id"]: row for row in read_jsonl(scores)}
    print(dict(Counter("error" if row.get("error") else "hit" if row["hit3"] else "miss" for row in rows.values())), flush=True)


if __name__ == "__main__":
    main()
