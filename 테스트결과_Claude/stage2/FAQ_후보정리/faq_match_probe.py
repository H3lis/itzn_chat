"""FAQ 데이터 디렉터리 두 개(수정 전/후)로 같은 질문 목록을 매칭해 결과를 비교한다.
사용: python faq_match_probe.py <old_data_dir> <new_data_dir> <out.json>
"""
import json
import logging
import os
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "chatbot_demo_v2"))
logging.disable(logging.WARNING)

from chatbot_demo_v2.config.settings import load_settings  # noqa: E402
from chatbot_demo_v2.scenario.loader import load_faq  # noqa: E402
from chatbot_demo_v2.scenario.matcher import SemanticScenarioMatcher  # noqa: E402
from robustness_tool.core import SpokenRobustnessEngine  # noqa: E402

QUERIES = [json.loads(l) for l in (ROOT / "테스트데이터_200문항/faq_colloquial_typo_100.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
EXTRA = [
    {"id": "PROBE_wifi_settings", "question": "학교 와이파이 설정을 좀 바꾸고 싶어요."},
    {"id": "PROBE_new_ap", "question": "학교에서 새로운 AP를 설치하고 싶어."},
    {"id": "PROBE_speed_measure", "question": "교실 인터넷 속도를 제가 직접 재볼 수 있는 방법이 있나요?"},
    {"id": "PROBE_old_ip", "question": "우리 교실에 IP를 새로 하나 받고 싶은데 제가 정해도 되나요?"},
    {"id": "PROBE_old_speed", "question": "우리 학교 인터넷 속도(청약속도)가 얼마인지 어디서 보나요?"},
    {"id": "PROBE_more_ap", "question": "AP를 더 달고 싶어요"},
    {"id": "PROBE_ip_self", "question": "IP 주소를 제가 마음대로 정해서 써도 되나요?"},
    {"id": "PROBE_ap_expand", "question": "교실 AP 증설 신청은 어떻게 해요?"},
    {"id": "PROBE_wifi_pw", "question": "학교 와이파이 비밀번호를 바꾸고 싶어요"},
]


def run(data_dir: str, eng) -> dict:
    s = load_settings()
    s = replace(s, data_dir=Path(data_dir))
    faq = load_faq(s.faq_path)
    m = SemanticScenarioMatcher(faq, threshold=s.scenario_match_threshold, margin=s.scenario_match_margin, settings=s)
    out = {}
    for q in QUERIES + EXTRA:
        norm = eng.run(q["question"])["preprocessed_query"]
        r = m.match(norm)
        cands = m.top_candidates(norm, 2)
        out[q["id"]] = {"decision": r.decision, "id": r.matched_id, "best": round(r.best_score or 0, 3),
                        "second": round(r.second_score or 0, 3), "cands": [c["faq_id"] for c in cands],
                        "expected": q.get("expected_faq_id")}
    return out


def main():
    eng = SpokenRobustnessEngine()
    old, new = run(sys.argv[1], eng), run(sys.argv[2], eng)
    Path(sys.argv[3]).write_text(json.dumps({"old": old, "new": new}, ensure_ascii=False, indent=1), encoding="utf-8")
    acc = lambda d: sum(1 for k, v in d.items() if v["expected"] and v["id"] == v["expected"] and v["decision"] in ("accept", "exact"))
    print("FAQ 100 정답(accept/exact):", acc(old), "->", acc(new))
    for k in old:
        if old[k] != new[k]:
            print("CHG", k, old[k], "->", new[k])


if __name__ == "__main__":
    main()
