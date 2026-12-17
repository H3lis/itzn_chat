"""Verify and compare the page rankings for the two archived RAG versions and the paper run."""

import argparse
import json
from pathlib import Path

from run_legacy_retrieval import DATASET, MANUAL_QUERY_SHA256, digest, read_jsonl
from summarize_paper_eval import compare, successful


def checked_ranks(rows, gold, page_key, hit_key):
    selected = {item_id: row for item_id, row in rows.items() if item_id in gold}
    for item_id, row in selected.items():
        pages = [tuple(page) for page in row[page_key]]
        if len(pages) > 3 or len(set(pages)) != len(pages):
            raise ValueError(f"Unexpected top-three pages for {item_id}: {pages}")
        if row[hit_key] != bool(gold[item_id].intersection(pages)):
            raise ValueError(f"Recorded hit disagrees with evidence for {item_id}")
    return selected


def write_comparison_table(path, results):
    first, second = results["test_1"], results["test_2"]
    if "all" not in first or "all" not in second:
        return

    def score(hits, n):
        return f"{hits}/{n} ({hits / n:.2%})"

    lines = ["# 초기 RAG와 현행 RAG의 Page_Hit@3 비교", "",
             "차이(%p)는 현행 RAG의 적중률에서 초기 버전의 적중률을 뺀 값이다.", "",
             "| 평가 범위 | 평가 문항 수 | 초기 버전 | 초기 Page_Hit@3 | 현행 Page_Hit@3 | 현행 − 초기 (%p) |",
             "| --- | ---: | --- | ---: | ---: | ---: |"]
    for scope, label in (("common_pdf", "주 비교 · 공통 PDF"), ("all", "보조 비교 · 전체")):
        for arm in ("test_1", "test_2"):
            row = results[arm][scope]
            n = row["n"]
            lines.append(f"| {label} | {n} | `{arm}` | {score(row['legacy_hits'], n)} | "
                         f"{score(row['current_hits'], n)} | {row['difference_percentage_points']:+.2f} |")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--legacy", type=Path, required=True)
    parser.add_argument("--current-rank", type=Path, required=True)
    parser.add_argument("--markdown", type=Path, help="Write the table once both replays have 100 valid results")
    args = parser.parse_args()
    dataset = DATASET / "manual_rag_100.jsonl"
    if digest(dataset) != MANUAL_QUERY_SHA256:
        raise ValueError("The paper dataset has changed")
    gold = {item["id"]: {(page["document_id"], page["page_number"]) for page in item["evidence"]}
            for item in read_jsonl(dataset)}
    current = checked_ranks(successful([args.current_rank]), gold, "reranked_pages", "reranked_hit3")
    if current.keys() != gold.keys():
        raise ValueError("The current ranking does not cover the 100 manual questions")

    result = {"current": {"valid": len(current), "hits": sum(row["reranked_hit3"] for row in current.values())}}
    for arm in ("test_1", "test_2"):
        folder = args.legacy / arm
        conditions_path = folder / "conditions.json"
        conditions = json.loads(conditions_path.read_text(encoding="utf-8")) if conditions_path.is_file() else {}
        if conditions and (conditions["dataset_sha256"] != MANUAL_QUERY_SHA256 or
                           conditions["version"] != arm or conditions["test2_pdfplumber"]):
            raise ValueError(f"Mismatched experiment conditions for {arm}")
        rows = checked_ranks(successful([folder / "rank.jsonl"]), gold, "pages", "hit3")
        result[arm] = {"valid": len(rows)}
        if rows.keys() == gold.keys() and conditions:
            shared = gold.keys() - set(conditions["gold_items_without_archived_sources"])
            for name, ids in (("all", gold.keys()), ("common_pdf", shared)):
                n, old, new, wins, losses, p_value = compare(
                    {item_id: rows[item_id] for item_id in ids}, current, "hit3", "reranked_hit3")
                result[arm][name] = {"n": n, "legacy_hits": old, "current_hits": new,
                                     "current_only_hits": wins, "legacy_only_hits": losses,
                                     "difference_percentage_points": 100 * (new - old) / n,
                                     "mcnemar_exact_p": p_value}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    if args.markdown:
        write_comparison_table(args.markdown, result)


if __name__ == "__main__":
    main()
