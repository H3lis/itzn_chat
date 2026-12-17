"""본시험 데이터셋 라벨 사전 점검: 메시지 턴을 실제 FAQ 매처에 넣어 예상 라우트와 후보를 기록한다.

저장소 루트에서 실행한다(로컬 Ollama 임베딩 + 설정된 리랭커 사용).
    .venv\\Scripts\\python.exe -X utf8 테스트데이터_본시험\\precheck_matcher.py

- 목적은 라벨 실수(더 맞는 FAQ 를 빠뜨림, 오타·ID 오류)를 찾는 것이다. 제품이 틀리는 문항을 고치거나 빼는 데 쓰지 않는다.
- 라우트 예측은 graph/routing.decide_route 와 같은 규칙이다(채택→faq, 되묻기 하한 이상 미채택→clarify, 그 외→rag3x).
- 대화 맥락이 필요한 턴(번호 선택, 후속 버튼, 되묻기 응답)과 합성 픽스처 턴은 건너뛴다.
"""
import json
import logging
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "chatbot_demo_v2"))
logging.disable(logging.WARNING)

from chatbot_demo_v2.config.settings import load_settings  # noqa: E402
from chatbot_demo_v2.scenario.loader import load_faq  # noqa: E402
from chatbot_demo_v2.scenario.matcher import SemanticScenarioMatcher  # noqa: E402
from robustness_tool.core import SpokenRobustnessEngine  # noqa: E402

DATA = ROOT / "테스트데이터_본시험/e2e_golden_dataset.jsonl"
OUT = ROOT / "테스트데이터_본시험/precheck_matcher.json"


def main() -> int:
    s = load_settings()
    m = SemanticScenarioMatcher(load_faq(s.faq_path), threshold=s.scenario_match_threshold,
                                margin=s.scenario_match_margin, settings=s)
    eng = SpokenRobustnessEngine()
    floor = float(getattr(s, "clarify_min_score", 0.35) or 0.0)
    rows = []
    for line in DATA.read_text(encoding="utf-8").splitlines():
        sess = json.loads(line)
        prev_ctx = False
        for t in sess["turns"]:
            inp, exp = t["input"], t["expected"]
            if inp["kind"] != "message" or inp.get("substitute_from_fixture") or exp.get("select_by_position"):
                prev_ctx = True
                continue
            if prev_ctx and t["turn_index"] > 1 and not sess["dataset_group"].startswith("DS-3C"):
                continue
            norm = eng.run(inp["text"])["preprocessed_query"]
            r = m.match(norm)
            cands = [c["faq_id"] for c in m.top_candidates(norm, 2)]
            best = r.best_score or 0.0
            route = "faq" if r.decision in ("exact", "accept") else ("clarify" if best >= floor else "rag3x")
            targets = (exp.get("target_faq_ids") or []) + (exp.get("acceptable_faq_ids") or [])
            groups = exp.get("clarify_required_groups") or []
            row = {"session_id": sess["session_id"], "group": sess["dataset_group"], "turn": t["turn_index"],
                   "normalized": norm, "decision": r.decision, "matched": r.matched_id, "best": round(best, 3),
                   "second": round(r.second_score or 0, 3), "cands": cands, "pred_route": route,
                   "route_ok": route in (exp.get("route_in") or [route])
                   # 보류(abstain)는 RAG 경로 안에서 정해진다. 매처 단계에서는 rag3x 로 가면 맞다.
                   or ("abstain" in (exp.get("route_in") or []) and route == "rag3x")}
            if route == "faq" and targets:
                row["faq_ok"] = r.matched_id in targets
            if groups and route == "clarify":
                row["clarify_required_ok"] = all(any(c in cands for c in g) for g in groups)
                pool = {x for g in groups for x in g} | set(exp.get("clarify_allowed_ids") or [])
                row["clarify_unrelated"] = [c for c in cands if c not in pool]
            rows.append(row)
            prev_ctx = False
    OUT.write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding="utf-8")
    by = Counter()
    for r in rows:
        g = r["group"][:5]
        by[(g, "n")] += 1
        by[(g, "route_ok")] += bool(r["route_ok"])
        by[(g, "faq_ok")] += bool(r.get("faq_ok"))
    for g in sorted({k[0] for k in by}):
        print(f"{g}: 턴 {by[(g, 'n')]}, 예상 라우트 일치 {by[(g, 'route_ok')]}, FAQ 정답 {by[(g, 'faq_ok')]}")
    for r in rows:
        bad = (not r["route_ok"]) or r.get("faq_ok") is False or r.get("clarify_required_ok") is False or r.get("clarify_unrelated")
        if bad:
            print("CHECK", r["session_id"], f"t{r['turn']}", r["pred_route"], r["decision"], r["matched"], r["best"], r["second"],
                  r["cands"], "| 정규화:", r["normalized"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
