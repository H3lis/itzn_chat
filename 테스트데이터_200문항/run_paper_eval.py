"""Evaluate the fixed FAQ and manual JSONL files. Save resumable item-level JSONL."""

import argparse
import json
import shutil
import sys
import time
import uuid
from pathlib import Path

DATASET = Path(__file__).resolve().parent
ROOT = DATASET.parent
sys.path.insert(0, str(ROOT))


def load_items(filename):
    return [json.loads(line) for line in (DATASET / filename).read_text(encoding="utf-8").splitlines() if line]


def unique_pages(items):
    return list(dict.fromkeys((item["doc_slug"], int(item["page_number"])) for item in items))[:3]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["rank", "route", "graph", "numeric-pair"])
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--group", choices=["all", "faq", "rag"], default="all")
    parser.add_argument("--start", type=int, default=1, help="First one-based row in each selected dataset")
    parser.add_argument("--limit", type=int, default=100, help="Number of rows from each selected dataset")
    args = parser.parse_args()
    args.out.parent.mkdir(parents=True, exist_ok=True)

    from chatbot_demo_v2.config.settings import load_settings
    from chatbot_demo_v2.rag.adapter_util import prepare_ragcore_imports
    from chatbot_demo_v2.robustness_tool import SpokenRobustnessEngine
    from chatbot_demo_v2.scenario.loader import load_faq
    from chatbot_demo_v2.scenario.matcher import SemanticScenarioMatcher, normalize_text

    settings = load_settings()
    prepare_ragcore_imports(settings)
    engine = SpokenRobustnessEngine(config=settings)
    faq = load_faq(settings.faq_path)

    if args.mode == "rank":
        import numpy as np
        from rag3.config import load_config
        from rag3.flat_index import get_flat_chunk_index
        from rag3.retrieve import run_retrieval

        matcher = SemanticScenarioMatcher(faq, settings.scenario_match_threshold,
                                          settings.scenario_match_margin, settings=settings)
        if not matcher._ensure():
            raise RuntimeError("Semantic matcher initialization failed")
        backend = matcher._backend
        config = load_config(settings.ragcore_config)
        index = get_flat_chunk_index(config, backend)
        if any(i["expected_faq_id"] not in matcher._ids for i in load_items("faq_colloquial_typo_100.jsonl")):
            raise ValueError("Some target FAQ IDs are absent from the embedding index")

        # The two ranking arms for a question share precisely the same query vector.
        class QueryVector:
            backend_id = backend.backend_id

            def __init__(self, vector):
                self.vector = vector

            def embed(self, texts, *, is_query=False):
                if not is_query or len(texts) != 1:
                    raise ValueError("Expected one query embedding")
                return [self.vector]

        def compare(item):
            raw = item["question"]
            question = raw
            if settings.robustness_tool_enabled and not faq.exact(normalize_text(raw)):
                question = engine.run(raw)["final_query"]
            if item["dataset_type"] == "faq_colloquial_typo":
                question = normalize_text(question)
            vector = backend.embed([question], is_query=True)[0]
            if item["dataset_type"] == "faq_colloquial_typo":
                expected = item["expected_faq_id"]
                qvec = np.asarray(vector, dtype=np.float32)
                cosine = matcher._mat @ (qvec / (np.linalg.norm(qvec) + 1e-8))
                dense_id = matcher._ids[int(np.argmax(cosine))]
                matcher._backend = QueryVector(vector)
                candidates = matcher.top_candidates(question, k=3)
                if not candidates or all(candidate["score"] == 0.0 for candidate in candidates):
                    raise RuntimeError("FAQ reranker returned no usable scores")
                matched = matcher.match(question)
                return {"normalization": question, "dense_id": dense_id,
                        "reranked": candidates, "dense_hit1": dense_id == expected,
                        "reranked_hit1": candidates[0]["faq_id"] == expected,
                        "base_match_decision": matched.decision,
                        "base_accepted_target": matched.decision in ("exact", "accept") and matched.matched_id == expected}

            initial = index.query(question, n_results=config.retrieve_candidates, query_embedding=vector)
            baseline = unique_pages([candidate.metadata for candidate in initial])
            retrieval = run_retrieval(question, config, QueryVector(vector))
            if initial and (not retrieval.candidate_chunks or
                            all(c["rerank_score"] == 0.0 for c in retrieval.candidate_chunks)):
                raise RuntimeError("RAG reranker returned no usable scores")
            reranked = unique_pages(retrieval.candidate_chunks or [])
            selected = unique_pages(retrieval.selected_pages)
            expected = {(p["document_id"], p["page_number"]) for p in item["evidence"]}
            return {"normalization": question, "hybrid_pages": baseline, "reranked_pages": reranked,
                    "selected_pages": selected, "hybrid_hit3": bool(expected.intersection(baseline)),
                    "reranked_hit3": bool(expected.intersection(reranked)),
                    "selected_hit3": bool(expected.intersection(selected))}

    else:
        from dataclasses import replace
        from chatbot_demo_v2.app.dependencies import build_context

        isolated = args.out.parent / "isolated_data"
        isolated.mkdir(exist_ok=True)
        for filename in ("faq.json", "scenarios.json", "faq_embeddings.json", "faq_doc_links.json", "doc_policy.json"):
            source = settings.data_dir / filename
            if source.is_file():
                shutil.copy2(source, isolated / filename)
        context = build_context(replace(settings, data_dir=isolated, evidence_root=isolated / "evidence", rag_cache_ttl_s=0))
        if args.mode in ("graph", "numeric-pair"):
            context.rag_adapter.warm_up(deep=False)

        def compare(item):
            if args.mode == "numeric-pair":
                from rag3 import metrics

                adapter = context.rag_adapter
                measure = metrics.RunMetrics()
                adapter._deps.scratch.update(metrics=measure, progress=None)
                query = engine.run(item["question"])["final_query"]
                data = {"question": query, "run_id": f"numeric-{uuid.uuid4().hex}", "history": []}
                draft = final = None
                with metrics.run_metrics(measure):
                    for event in adapter._subgraph.stream(data, stream_mode="updates"):
                        if event.get("answer_node"):
                            answer = event["answer_node"].get("answer") or {}
                            draft = answer.get("final_answer")
                        if event.get("finalize"):
                            final = event["finalize"].get("result") or {}
                return {"draft": draft, "answer": (final or {}).get("final_answer"),
                        "answer_path": (final or {}).get("answer_path"),
                        "metrics": measure.to_dict()}

            session = f"paper-{uuid.uuid4().hex}"
            thread = context.session_registry.thread_id(session)
            options = {"interrupt_before": ["scenario_answer", "rag3x_answer", "clarify_node"]} if args.mode == "route" else {}
            state = context.graph.invoke({"session_id": session, "thread_id": thread, "input_type": "text",
                                          "user_input": item["question"]}, {"configurable": {"thread_id": thread}}, **options)
            evidence = [{"document_id": node.get("document_id"), "page_number": node.get("page_number")}
                        for node in state.get("evidence") or []]
            expected = {(p["document_id"], p["page_number"]) for p in item.get("evidence", [])}
            source = state.get("source_meta") or {}
            actual_id = state.get("faq_id") or (state.get("scenario_match") or {}).get("matched_id")
            return {"route": state.get("route"), "route_reason": state.get("route_reason"),
                    "answer": state.get("final_answer"), "evidence": evidence,
                    "faq_id": actual_id if state.get("route") == "faq" else None,
                    "citation_hit": bool(expected.intersection((p["document_id"], p["page_number"]) for p in evidence)) if expected else None,
                    "confidence": state.get("confidence"), "timings": state.get("timings"),
                    "answer_path": state.get("answer_path"), "source_type": source.get("type")}

    completed = set()
    if args.out.exists():
        for line in args.out.read_text(encoding="utf-8").splitlines():
            row = json.loads(line)
            if not row.get("error"):
                completed.add(row["id"])

    files = {"faq": "faq_colloquial_typo_100.jsonl", "rag": "manual_rag_100.jsonl"}
    names = files.values() if args.group == "all" else [files[args.group]]
    groups = [load_items(name) for name in names]
    if args.mode == "numeric-pair":
        groups = [[item for item in group if item.get("content_type") == "table_numeric"] for group in groups]
    groups = [group[args.start - 1:args.start - 1 + args.limit] for group in groups]
    with args.out.open("a", encoding="utf-8") as output:
        for item in (item for group in groups for item in group if item["id"] not in completed):
            start = time.perf_counter()
            row = {"id": item["id"], "dataset_type": item["dataset_type"],
                   "type": item.get("variation_type") or item.get("content_type")}
            try:
                row.update(compare(item))
            except Exception as error:
                row["error"] = f"{type(error).__name__}: {error}"
            row["elapsed_seconds"] = round(time.perf_counter() - start, 4)
            output.write(json.dumps(row, ensure_ascii=False) + "\n")
            output.flush()
            print(row["id"], row.get("error") or row.get("route") or "ok", row["elapsed_seconds"], flush=True)


if __name__ == "__main__":
    main()
