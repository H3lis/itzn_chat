"""7단계 라벨 정비: 테스트결과_통합_Claude.md 6장 8항목을 세 파일럿 데이터셋에 반영한다.

저장소 루트에서 한 번만 실행한다(다시 실행해도 결과는 같다).
    .venv\\Scripts\\python.exe -X utf8 테스트결과_Claude\\stage2\\라벨정비_재시험\\relabel_stage7.py

수정 전 라벨은 git 이력(커밋 5c633bc4)에 남아 있다.

공통 스키마(세 세트 동일)
- 되묻기 후보: clarify_required_groups(그룹마다 1개 이상 노출돼야 함) + clarify_allowed_ids(노출돼도 되는 후보 풀).
  clarify_candidate_ids / acceptable_extra_candidate_ids 는 쓰지 않는다.
- 되묻기 선택 입력: {"kind": "clarify_choice", "faq_id": ...}
- 번호로 고르는 입력: {"kind": "message", "text": "N번이요"} + expected.select_by_position = N
- 되묻기 OFF(운영 설정) 기대값: expected.when_clarify_off 에 덮어쓸 키만 둔다.
- FAQ ID 와 시나리오 노드 ID 분리: target_faq_ids / target_scenario_node_ids
- 근거: evidence_any[].document_id 는 ragdata/source_parsed 의 slug, page_number 는 PDF 물리 페이지.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FILES = {
    "Claude": ROOT / "테스트데이터_Claude/pilot_dataset.jsonl",
    "Codex": ROOT / "테스트데이터_Codex/pilot_dataset.jsonl",
    "Gemini": ROOT / "테스트데이터_Gemini/pilot_e2e_dataset.jsonl",
}
GEMINI_PRETTY = ROOT / "테스트데이터_Gemini/pilot_e2e_dataset_pretty.json"
CAT_TO_SLUG = {"cat_0003": "5-c9ff266c", "cat_0008": "doc-8bc422d9", "cat_0012": "20260702-80cc24f0"}
OFF_ANSWER = {"route_in": ["faq", "rag3x"], "response_type": "answer"}


def load(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.read_text(encoding="utf-8").splitlines() if l.strip()]


def save(p: Path, rows: list[dict], compact: bool) -> None:
    sep = (",", ":") if compact else (", ", ": ")
    p.write_text("".join(json.dumps(r, ensure_ascii=False, separators=sep) + "\n" for r in rows), encoding="utf-8")


def turn(s: dict, i: int) -> dict:
    return s["turns"][i - 1]


def set_clarify(exp: dict, groups: list[list[str]], allowed: list[str], note: str | None = None) -> None:
    exp.pop("clarify_candidate_ids", None)
    exp.pop("acceptable_extra_candidate_ids", None)
    exp["clarify_required_groups"] = groups
    exp["clarify_allowed_ids"] = allowed
    if note:
        exp["label_note_stage7"] = note


def position(exp: dict, n: int) -> None:
    for k in ("resolve_by_position", "ordinal_position", "selected_candidate_rank"):
        exp.pop(k, None)
    exp["select_by_position"] = n


# ---------------- Claude ----------------
def fix_claude(rows: list[dict]) -> None:
    by = {s["session_id"]: s for s in rows}
    # 2. 되묻기
    e = turn(by["CL_DS3A_001"], 1)["expected"]
    set_clarify(e, [["유무선통합관제:11", "유무선통합관제:12", "유무선통합관제:13"]], ["유무선통합관제:50"],
                "SSID 이름·비밀번호·사용여부 중 하나 이상. 후보는 2개만 보이므로 특정 2개를 동시에 요구하지 않는다.")
    e["when_clarify_off"] = dict(OFF_ANSWER)
    e = turn(by["CL_DS3B_001"], 1)["expected"]
    set_clarify(e, [["유무선통합관제:2", "유무선통합관제:3"], ["스쿨넷:46", "유무선통합관제:7", "유무선통합관제:5"]], [],
                "WEISS 로그인 1개 + 스쿨넷 이용관리시스템 로그인 1개. 스쿨넷:46과 통합관제:7은 같은 시스템의 로그인 문제라 어느 쪽이든 된다. "
                "2단계에서 같은 질문의 FAQ(유무선통합관제:52, 두 시스템 모두 안내)가 생겨 그 FAQ로 바로 답해도 맞다.")
    e.pop("expected_candidate_positions", None)
    e["route_in"] = ["clarify", "faq"]
    e["response_type"] = "answer_or_clarify"
    e["target_faq_ids"] = ["유무선통합관제:52"]
    e2 = turn(by["CL_DS3B_001"], 2)["expected"]
    position(e2, 2)
    e2["target_faq_ids"] = ["스쿨넷:46", "유무선통합관제:7", "유무선통합관제:5", "유무선통합관제:2", "유무선통합관제:3"]
    e2["scoring"] = "select_by_position: 직전 턴에 실제로 보인 2번째 후보와 답변 FAQ가 같아야 한다."
    e = turn(by["CL_DS3C_001"], 1)["expected"]
    set_clarify(e, [["무선망:19", "학내망:17", "무선망:22", "학내망:11", "스쿨넷:11"]], ["학내망:10"],
                "동시 접속·특정 시간대·회선 용량 의도 중 하나 이상.")
    e["when_clarify_off"] = dict(OFF_ANSWER)
    # 1. 거절 라우트
    turn(by["CL_DS5B_001"], 1)["expected"]["route_in"] = ["abstain"]
    # 4. DS-4 시드 용도 구분
    for sid in ("CL_DS4A_001", "CL_DS4B_001"):
        by[sid]["seed_purpose"] = "overtrigger_regression"
        by[sid]["seed_note"] = "시드 FAQ가 겹치는 FAQ 쌍에 걸린다(겹치는_FAQ_쌍.md). 후속 체인 측정이 아니라 과발동 회귀용으로 둔다."
    if "CL_DS4C_001" not in by:
        rows.insert([s["session_id"] for s in rows].index("CL_DS4B_001") + 1, {
            "session_id": "CL_DS4C_001", "dataset_group": "DS-4C",
            "source_refs": ["chatbot_demo_v2/data/faq.json#학내망:12"], "source_group_id": "학내망:12",
            "seed_purpose": "followup_chain",
            "seed_note": "시드 FAQ가 겹치는 FAQ 쌍(리랭커 0.90 이상)에 없다. 후속 버튼 연쇄의 가용성·중복·순환만 본다.",
            "turns": [
                {"turn_index": 1, "input": {"kind": "message", "text": "교실 인터넷 속도를 제가 직접 재볼 수 있는 방법이 있나요?"},
                 "expected": {"route_in": ["faq"], "response_type": "answer", "target_faq_ids": ["학내망:12"],
                              "answer_facts": ["속도 측정 사이트나 앱으로 다운로드·업로드 속도를 잰다.",
                                               "평소 상태와 스위치에 기기 한 대만 연결한 상태를 비교한다."],
                              "followup": {"presence": "required", "min_buttons": 1, "max_buttons": 2, "related_evidence": True},
                              "click_expected_next": {"button_index": 0}}},
                {"turn_index": 2, "input": {"kind": "followup_click", "button_index": 0},
                 "expected": {"selected_topic": "dynamic:button_text", "answer_matches_selected_topic": True,
                              "no_repeat_topics_from": "all_previous_turns",
                              "followup": {"presence": "optional", "max_buttons": 2, "allow_end": True},
                              "click_expected_next": {"button_index": 0, "skip_if_ended": True}}},
                {"turn_index": 3, "input": {"kind": "followup_click", "button_index": 0},
                 "expected": {"skip_if_previous_ended": True, "selected_topic": "dynamic:button_text",
                              "answer_matches_selected_topic": True, "no_repeat_topics_from": "all_previous_turns",
                              "followup": {"presence": "optional", "max_buttons": 2, "allow_end": True}}},
            ]})


# ---------------- Codex ----------------
def fix_codex(rows: list[dict]) -> None:
    by = {s["session_id"]: s for s in rows}
    # 3. DS-2 입력: FAQ 원문과 같은 문장 교체
    t = turn(by["P_DS2B_001"], 1)
    t["input"]["text"] = "수업하는데 와이파이가 자꾸 끊기고 느려져요."
    t["expected"]["label_note_stage7"] = "원래 입력이 학내망:10 질문 원문과 같아 정확 일치로 정규화를 건너뛰었다. 어순·어미를 바꾼 문장으로 교체."
    for sid in ("P_DS3A_001", "P_DS3B_001"):
        e = turn(by[sid], 1)["expected"]
        e.pop("expected_candidate_positions", None)
        set_clarify(e, [["유무선통합관제:4", "스쿨넷:49"], ["유무선통합관제:12"]], ["유무선통합관제:7"],
                    "계정 비밀번호(통합관제:4 또는 스쿨넷:49) 1개 + 와이파이 비밀번호(통합관제:12) 1개.")
        e["when_clarify_off"] = dict(OFF_ANSWER)
    position(turn(by["P_DS3B_001"], 2)["expected"], 1)
    e2 = turn(by["P_DS3B_001"], 2)["expected"]
    e2["target_faq_ids"] = ["유무선통합관제:4", "유무선통합관제:12", "스쿨넷:49"]
    e2["scoring"] = "select_by_position: 직전 턴에 실제로 보인 1번째 후보와 답변 FAQ가 같아야 한다."
    e2.pop("contextualization_mode", None)
    e = turn(by["P_DS3C_001"], 1)["expected"]
    e["when_clarify_off"] = dict(OFF_ANSWER)
    e["clarify_allowed_ids"] = ["스쿨넷:17", "학내망:7", "학내망:2", "학내망:5", "학내망:3", "무선망:14", "스쿨넷:16"]


# ---------------- Gemini ----------------
def fix_gemini(rows: list[dict]) -> None:
    by = {s["session_id"]: s for s in rows}
    # 5. FAQ ID / 시나리오 노드 분리
    e = turn(by["PILOT_DS1A_001"], 1)["expected"]
    e["target_faq_ids"] = [x for x in e["target_faq_ids"] if not x.startswith("scenario:")]
    e["target_scenario_node_ids"] = ["callcenter.answer"]
    # 7. PILOT_DS1B: FAQ 근거가 없는 출력·날인·업로드 제거
    turn(by["PILOT_DS1B_001"], 1)["expected"]["answer_facts"] = [
        "처음 쓰는 학교는 로그인 전에 '이용기관 등록신청'(담당자 이메일 인증, 주소, 사업자등록증)을 먼저 한다.",
        "관리자 승인 뒤 승인완료 메일이 오고, 이미 등록된 학교는 로그인 후 '이용신청 관리' → '이용신청'에서 신청한다.",
    ]
    # 5. 근거 문서 ID → slug, PILOT_DS2A 같은 내용의 최고관리자 매뉴얼 페이지 추가
    for s in rows:
        for t in s["turns"]:
            for ev in t["expected"].get("evidence_any") or []:
                if ev.get("document_id") in CAT_TO_SLUG:
                    ev["document_id"] = CAT_TO_SLUG[ev["document_id"]]
    ev = turn(by["PILOT_DS2A_001"], 1)["expected"]["evidence_any"]
    if not any(x.get("document_id") == "20260702-6658f5d9" for x in ev):
        ev.append({"document_id": "20260702-6658f5d9", "document_title": "통합관제(최고관리자)_20260702.pdf", "page_number": 80,
                   "note": "사용자 매뉴얼 p53과 같은 'AP 장비 추가·엑셀업로드' 설명"})
    # 3. DS-2 입력 교체
    t = turn(by["PILOT_DS2B_001"], 1)
    t["input"]["text"] = "이용관리시스템 로그인하려는데 관리자를 선택하라는 화면만 떠요. 어떡해요?"
    t["expected"]["label_note_stage7"] = ("원래 입력이 유무선통합관제:5 별칭과 거의 같아 정규화를 건너뛰었고, '통합관제'라고 적어 FAQ(스쿨넷 이용관리시스템)와 "
                                          "시스템도 달랐다. 로그인 어간 보호를 그대로 볼 수 있게 교체.")
    # 7. PILOT_DS2C 기대 FAQ: '자꾸 끊켜요'(끊김 반복)는 학내망:10이 원문상 더 가깝다
    e = turn(by["PILOT_DS2C_001"], 1)["expected"]
    e["normalization"]["canonical_question_id"] = "학내망:10"
    e["target_faq_ids"] = ["학내망:10"]
    e["acceptable_faq_ids"] = ["무선망:13", "무선망:42"]
    e["target_faq_check_when"] = "route_is_faq"
    e["label_note_stage7"] = "무선망:13(현 학내망:16)은 '우리 교실만 안 됨', 학내망:10은 '수업 중 자꾸 끊김'. 입력은 끊김 반복이라 학내망:10을 정답으로 둔다."
    # 2. 되묻기
    e = turn(by["PILOT_DS3A_001"], 1)["expected"]
    set_clarify(e, [["유무선통합관제:4", "스쿨넷:49"], ["유무선통합관제:12"]], ["유무선통합관제:7"],
                "후보는 2개만 보이므로 3개 동시 요구 대신 계정 비밀번호 1개 + 와이파이 비밀번호 1개.")
    e["when_clarify_off"] = dict(OFF_ANSWER)
    t2 = turn(by["PILOT_DS3A_001"], 2)
    t2["input"] = {"kind": "clarify_choice", "faq_id": "유무선통합관제:12"}
    e = turn(by["PILOT_DS3B_001"], 1)["expected"]
    set_clarify(e, [["무선망:29"]], ["유무선통합관제:8", "학내망:29"],
                "'새 AP 설치'를 직접 다루는 FAQ는 없다. 설치 주체(무선망:29)가 가장 가깝다. 통합관제:8(AP 대수 확인)은 허용 후보로만 둔다. "
                "매뉴얼의 'AP 장비 추가'(통합관제 사용자 p53)로 답해도 된다.")
    e["when_clarify_off"] = dict(OFF_ANSWER)
    e2 = turn(by["PILOT_DS3B_001"], 2)["expected"]
    position(e2, 1)
    e2.pop("bypass_contextualize_llm", None)
    e = turn(by["PILOT_DS3C_001"], 1)["expected"]
    set_clarify(e, [["학내망:8", "학내망:12", "무선망:17"]], ["스쿨넷:11", "스쿨넷:13", "학내망:11", "무선망:22", "무선망:19", "학내망:10"],
                "학내망:8('인터넷이 너무 느려요. 어디가 문제인지')이 원문상 가장 가깝다. 점검·측정 FAQ 1개 이상, 회선 용량 FAQ는 허용 후보.")
    e["when_clarify_off"] = dict(OFF_ANSWER)
    # 7. PILOT_DS5A_002 원문 표기('-72dbm > 매우 양호, -90 dbm이하 불량')
    e = turn(by["PILOT_DS5A_002"], 1)["expected"]
    e["answer_facts"] = ["매우양호 판정 기준: -72dBm 초과", "불량 판정 기준: -90dBm 이하"]
    for sv in e["evidence_any"][0]["structured_values"]:
        sv["comparator"] = {"매우양호": "초과", "불량": "이하"}[sv["condition"]]
    # FAQ 후보 정리(2026-12-17, apply_faq_cleanup_20261217.py) 뒤: 새 AP 설치 FAQ 무선망:86 이 생겨
    # 이 질문에 바로 답하는 것이 정답이 됐다(CL_DS3B 와 통합관제:52 의 관계와 같다).
    e = turn(by["PILOT_DS3B_001"], 1)["expected"]
    set_clarify(e, [["무선망:86", "무선망:29"]], ["유무선통합관제:8"],
                "무선망:86(새 AP 설치·증설, 2026-12-17 추가)이 직접 대응한다. 되묻는다면 설치 FAQ 또는 설치 주체(무선망:29)가 있어야 한다. "
                "학내망:29는 질문을 'PC·기기 IP'로 좁혀 허용 후보에서 뺐다.")
    e["route_in"] = ["clarify", "faq"]
    e["response_type"] = "answer_or_clarify"
    e["target_faq_ids"] = ["무선망:86"]
    e["when_clarify_off"] = {"route_in": ["faq", "rag3x"], "response_type": "answer"}
    e2 = turn(by["PILOT_DS3B_001"], 2)["expected"]
    e2["route_in"] = ["faq", "rag3x"]
    e2["scoring"] = "select_by_position: 직전 턴에 실제로 보인 1번째 후보와 답변 FAQ가 같아야 한다. 직전 턴에 후보가 없으면 판정하지 않는다."
    # 8. 세트 간 그룹 비교용: 다른 세트에 없는 추가 세션 표시
    for sid in ("PILOT_DS5A_002", "PILOT_DS5C_002"):
        by[sid]["comparison_core"] = False
        by[sid]["comparison_note"] = "세트별 그룹 비교(그룹당 3세션)에서는 빼고, 전체 합계와 DS-5A·DS-5C 목표 집계에는 넣는다."


def slug_by_filename() -> dict[str, str]:
    out = {}
    for mf in (ROOT / "chatbot_demo_v2/ragdata/source_parsed").glob("*/manifest.json"):
        pages = json.loads(mf.read_text(encoding="utf-8")).get("pages") or []
        if pages:
            out[pages[0]["document_name"]] = mf.parent.name
    return out


def fix_evidence_ids(rows: list[dict], names: dict[str, str]) -> None:
    """5. 파일명으로 적힌 문서 ID를 slug로 바꾸고 파일명은 document_title로 옮긴다."""
    slugs = set(names.values())
    for s in rows:
        for t in s["turns"]:
            for ev in t["expected"].get("evidence_any") or []:
                did = ev.get("document_id")
                if did and did not in slugs and did in names:
                    ev.setdefault("document_title", did)
                    ev["document_id"] = names[did]


def main() -> int:
    names = slug_by_filename()
    for name, fn in (("Claude", fix_claude), ("Codex", fix_codex), ("Gemini", fix_gemini)):
        rows = load(FILES[name])
        fn(rows)
        fix_evidence_ids(rows, names)
        save(FILES[name], rows, compact=name != "Gemini")
        if name == "Gemini":
            GEMINI_PRETTY.write_bytes(json.dumps(rows, ensure_ascii=False, indent=2).replace("\n", "\r\n").encode("utf-8"))
        print(name, len(rows), "세션")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
