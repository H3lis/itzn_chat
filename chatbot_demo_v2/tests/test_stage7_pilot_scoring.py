"""7단계: 파일럿 채점기의 라벨 스키마(필수 후보 그룹·허용 후보 풀·되묻기 OFF 기대값·보류 route·시나리오 노드 분리)."""
from __future__ import annotations

import importlib.util
from pathlib import Path

_P = Path(__file__).resolve().parents[1] / "scripts" / "pilot" / "score_pilot.py"
_spec = importlib.util.spec_from_file_location("score_pilot_s7", _P)
sp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sp)


def _cands(*ids):
    return {"candidates": [{"faq_id": i, "question": f"q{i}"} for i in ids]}


def test_shown_candidates_clarify_card_and_fallback_only():
    assert sp.shown_candidates({"type": "clarify", "clarify": _cands("a", "b", "c")}) == ["a", "b", "c"]
    fb = {"type": "answer", "clarify": _cands("a", "b", "c"), "followup": {"button_source": "clarify_candidates_fallback"}}
    assert sp.shown_candidates(fb) == ["a", "b"]
    # 답변에 자체 후속 버튼이 있으면 후보는 화면에 안 보인다
    tag = {"type": "answer", "clarify": _cands("a", "b"), "followup": {"button_source": "followup_tag"}}
    assert sp.shown_candidates(tag) == []


def test_required_groups_any_of_each_group_and_pool():
    t = {"expected": {"response_type": "clarify", "clarify_required_groups": [["x", "y"], ["z"]], "clarify_allowed_ids": ["w"]},
         "response": {"type": "clarify", "route": "clarify", "clarify": _cands("y", "z")}}
    sc = sp.score_turn(t)
    assert sc["clarify_required_ok"] is True and sc["clarify_pool_ok"] is True
    t["response"]["clarify"] = _cands("y", "q")
    sc = sp.score_turn(t)
    assert sc["clarify_required_ok"] is False and sc["clarify_missing"] == [["z"]]
    assert sc["clarify_unrelated"] == ["q"] and sc["clarify_pool_ok"] is False


def test_legacy_candidate_ids_all_required():
    t = {"expected": {"response_type": "clarify", "clarify_candidate_ids": ["a", "b", "c"]},
         "response": {"type": "clarify", "route": "clarify", "clarify": _cands("a", "b")}}
    assert sp.score_turn(t)["clarify_required_ok"] is False


def test_when_clarify_off_overrides_route_and_type():
    t = {"expected": {"route_in": ["clarify"], "response_type": "clarify",
                      "when_clarify_off": {"route_in": ["faq", "rag3x"], "response_type": "answer"}},
         "response": {"type": "answer", "route": "rag3x"}}
    assert sp.score_turn(t)["route_ok"] is False
    sc = sp.score_turn(t, clarify_off=True)
    assert sc["route_ok"] is True and sc["type_ok"] is True


def test_abstain_route_is_scored():
    t = {"expected": {"route_in": ["abstain"], "response_type": "answer"}, "response": {"type": "answer", "route": "abstain"}}
    assert sp.score_turn(t)["route_ok"] is True
    t["response"]["route"] = "rag3x"
    assert sp.score_turn(t)["route_ok"] is False


def test_scenario_node_ids_separate_from_faq_ids():
    t = {"expected": {"route_in": ["faq"], "response_type": "answer", "target_faq_ids": ["스쿨넷:8"],
                      "target_scenario_node_ids": ["callcenter.answer"]},
         "response": {"type": "answer", "route": "faq", "matched_faq_id": None, "scenario": {"node_id": "callcenter.answer"}}}
    assert sp.score_turn(t)["faq_ok"] is True


def test_direct_correct_answer_skips_clarify_requirement():
    t = {"expected": {"route_in": ["clarify", "faq"], "response_type": "answer_or_clarify", "target_faq_ids": ["무선망:86"],
                      "clarify_required_groups": [["무선망:86", "무선망:29"]]},
         "response": {"type": "answer", "route": "faq", "matched_faq_id": "무선망:86"}}
    sc = sp.score_turn(t)
    assert sc["faq_ok"] is True and sc.get("clarify_not_needed") is True and "clarify_required_ok" not in sc
    # 오답 FAQ 로 바로 답하면 여전히 후보 요구를 본다
    t["response"]["matched_faq_id"] = "학내망:29"
    assert sp.score_turn(t)["clarify_required_ok"] is False


def test_direct_correct_answer_with_followup_buttons_skips_clarify_requirement():
    """정답 FAQ 로 바로 답하고 후속 버튼(clarify.candidates)이 붙어도 되묻기 후보로 채점하지 않는다."""
    t = {"expected": {"route_in": ["clarify", "faq"], "response_type": "answer_or_clarify", "target_faq_ids": ["무선망:86"],
                      "clarify_required_groups": [["무선망:86", "무선망:29"]]},
         "response": {"type": "answer", "route": "faq", "matched_faq_id": "무선망:86",
                      "clarify": {"candidates": [{"faq_id": "무선망:4", "question": "AP 전원"}]}}}
    sc = sp.score_turn(t)
    assert sc.get("clarify_not_needed") is True and "clarify_required_ok" not in sc
