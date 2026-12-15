import json
import os
import re
from collections import Counter

BASE = r"c:\Users\ITZN\Desktop\챗봇"
OUT_DIR = os.path.join(BASE, "테스트데이터_200문항")

FAQ_PATH = os.path.join(OUT_DIR, "faq_colloquial_typo_100.jsonl")
RAG_PATH = os.path.join(OUT_DIR, "manual_rag_100.jsonl")


def norm_text(s: str) -> str:
    s = re.sub(r"[\s\x01\u200b\ufeff]+", "", s or "")
    return s.lower()


def load_jsonl(path: str) -> list[dict]:
    rows = []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def collect_existing_tuning() -> tuple[set[str], set[str]]:
    used_qs: set[str] = set()
    used_fids: set[str] = set()

    ev = json.load(open(os.path.join(BASE, "chatbot_demo_v2/data/eval_set.json"), encoding="utf-8"))["items"]
    for it in ev:
        used_qs.add(norm_text(it.get("question", "")))
        if it.get("expected_faq_id"):
            used_fids.add(it["expected_faq_id"])

    for rel in [
        "test_2/사전데이터/rag_eval_dataset.json",
        "test_2/사전데이터/vlm_probe_dataset.json",
        "test_3/사전데이터/synth_eval_dataset.json",
    ]:
        fp = os.path.join(BASE, rel)
        if os.path.exists(fp):
            for it in json.load(open(fp, encoding="utf-8")):
                used_qs.add(norm_text(it.get("question", "")))

    for rel in [
        "테스트데이터_Claude/pilot_dataset.jsonl",
        "테스트데이터_Codex/pilot_dataset.jsonl",
        "테스트데이터_Gemini/pilot_e2e_dataset.jsonl",
    ]:
        fp = os.path.join(BASE, rel)
        if os.path.exists(fp):
            for line in open(fp, encoding="utf-8"):
                if not line.strip():
                    continue
                s = json.loads(line)
                for t in s.get("turns", []):
                    used_qs.add(norm_text((t.get("input") or {}).get("text", "")))
                    exp = t.get("expected") or {}
                    for fid in exp.get("target_faq_ids") or []:
                        used_fids.add(fid)
                    if exp.get("expected_faq_id"):
                        used_fids.add(exp["expected_faq_id"])

    return used_qs, used_fids


def main() -> None:
    faq_rows = load_jsonl(FAQ_PATH)
    rag_rows = load_jsonl(RAG_PATH)

    assert len(faq_rows) == 100, f"FAQ count != 100 ({len(faq_rows)})"
    assert len(rag_rows) == 100, f"RAG count != 100 ({len(rag_rows)})"

    all_ids = [r["id"] for r in faq_rows + rag_rows]
    assert len(all_ids) == len(set(all_ids)) == 200, "Duplicate item IDs"

    all_q_norms = [norm_text(r["question"]) for r in faq_rows + rag_rows]
    assert len(all_q_norms) == len(set(all_q_norms)) == 200, "Duplicate questions within 200 set"

    used_qs, used_fids = collect_existing_tuning()

    # Load live faq.json and page_store.json
    faq_store = {
        e["id"]: e
        for e in json.load(open(os.path.join(BASE, "chatbot_demo_v2/data/faq.json"), encoding="utf-8"))["entries"]
    }
    faq_exact_norms = set()
    for e in faq_store.values():
        faq_exact_norms.add(norm_text(e["question"]))
        for a in e.get("aliases") or []:
            if isinstance(a, dict) and a.get("question"):
                faq_exact_norms.add(norm_text(a["question"]))

    page_store = json.load(open(os.path.join(BASE, "chatbot_demo_v2/ragdata/index/page_store.json"), encoding="utf-8"))

    # 1. Validate 100 FAQ items
    seen_fids = set()
    for r in faq_rows:
        fid = r["expected_faq_id"]
        qn = norm_text(r["question"])
        assert fid in faq_store, f"{r['id']}: invalid faq_id {fid}"
        assert fid not in used_fids, f"{r['id']}: overlaps existing tuning faq_id {fid}"
        assert fid not in seen_fids, f"{r['id']}: duplicate faq_id {fid}"
        seen_fids.add(fid)
        assert qn not in used_qs, f"{r['id']}: overlaps existing tuning question"
        assert qn not in faq_exact_norms, f"{r['id']}: question identical to canonical FAQ (not colloquial/typo)"

    # 2. Validate 100 Manual RAG items
    missing_anchors = []
    for r in rag_rows:
        qn = norm_text(r["question"])
        assert qn not in used_qs, f"{r['id']}: overlaps existing tuning question"
        assert qn not in faq_exact_norms, f"{r['id']}: exact collision with FAQ question"

        slug = r["expected_document_id"]
        pages = r["expected_pages"]
        assert pages, f"{r['id']}: empty expected_pages"

        combined = ""
        for p in pages:
            pk = f"{slug}_p{int(p):04d}"
            assert pk in page_store, f"{r['id']}: page key {pk} missing in page_store.json"
            meta = page_store[pk]["meta"]
            assert meta.get("document_name") == r["expected_document_name"], (
                f"{r['id']}: document_name mismatch"
            )
            combined += "\n" + page_store[pk]["text"]

        norm_combined = norm_text(combined)
        for anc in r.get("evidence_anchors") or []:
            if norm_text(anc) not in norm_combined:
                missing_anchors.append((r["id"], slug, pages, anc))

    assert not missing_anchors, f"Missing evidence anchors: {missing_anchors}"

    print("ALL CHECKS PASSED (200/200)!")
    print("  FAQ 100 by sheet:", dict(Counter(r["sheet"] for r in faq_rows)))
    print("  FAQ 100 by variation_type:", dict(Counter(r["variation_type"] for r in faq_rows)))
    print("  RAG 100 by document:", dict(Counter(r["expected_document_name"] for r in rag_rows)))
    print("  RAG 100 by content_type:", dict(Counter(r["content_type"] for r in rag_rows)))
    print("  Overlap with 122 existing tuning questions: 0/200")
    print("  Overlap with 33 existing tuning FAQ IDs: 0/100")
    print("  Verified evidence anchors in page_store.json: 100% (0 missing)")


if __name__ == "__main__":
    main()
