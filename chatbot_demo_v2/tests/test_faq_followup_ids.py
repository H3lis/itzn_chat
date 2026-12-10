# -*- coding: utf-8 -*-
"""FAQ 고정 후속 버튼(followup_ids) — "로그인이 안 돼요" → 시스템별 로그인 FAQ (2026-12-10)."""
from __future__ import annotations

from dataclasses import replace

import pytest

from chatbot_demo_v2.app.dependencies import build_context
from chatbot_demo_v2.rag.adapter_util import FakeRagAdapter
from chatbot_demo_v2.scenario.loader import load_faq

LOGIN = "유무선통합관제:52"


class _Llm:
    """FAQ 합성 결과에 LLM 후속 추천을 붙인다(고정 버튼이 이를 대신하는지 보려고)."""

    def chat(self, prompt, model=None):
        if "<followup_options>" in prompt:
            return ("<summary>시스템별로 확인해 주세요.</summary><details>상세</details>\n"
                    "<followup>관련 내용이 있습니다.</followup>\n"
                    "<followup_options>\n네, 와이파이 속도 측정에 대해 알려주세요\n</followup_options>")
        return None


_SHARED: dict = {}


@pytest.fixture(scope="module", autouse=True)
def _release_shared():
    yield
    _SHARED.clear()


def _ctx(settings):
    if not _SHARED:
        _SHARED["ctx"] = build_context(replace(settings, grader_enabled=False, clarify_enabled=False),
                                       rag_adapter=FakeRagAdapter(), llm=_Llm())
    return _SHARED["ctx"]


def _say(ctx, text, tid):
    return ctx.graph.invoke({"session_id": tid, "thread_id": tid, "input_type": "text", "user_input": text},
                            {"configurable": {"thread_id": tid}})


def test_로그인_FAQ_데이터(settings):
    faq = load_faq(settings.faq_path)
    e = faq.get(LOGIN)
    assert e.question == "로그인이 안 돼요" and e.followup_ids == ["유무선통합관제:2", "유무선통합관제:7"]
    for word in ("weiss.or.kr", "이용기관 등록신청", "swims.or.kr", "1899-0979", "1588-5509"):
        assert word in e.answer
    for fid in ("유무선통합관제:5", "유무선통합관제:7"):        # 분류 수정, 옛 질문은 별칭으로 유지
        x = faq.get(fid)
        assert x.fault_type == "이용관리시스템" and x.question.startswith("스쿨넷 이용관리시스템") and x.aliases
    assert all(f.followup_ids == [] for f in faq.entries if f.id != LOGIN)


def test_로그인_질문은_FAQ_답변과_시스템별_버튼(settings):
    ctx = _ctx(settings)
    out = _say(ctx, "로그인이 안 돼요", "fu1")
    faq = ctx.faq
    assert out["route"] == "faq" and out["scenario_match"]["matched_id"] == LOGIN
    btns = [c["question"] for c in (out.get("clarify") or {}).get("candidates") or []]
    assert btns == [faq.get("유무선통합관제:2").question, faq.get("유무선통합관제:7").question]
    assert "<followup" not in out["final_answer"]                     # LLM 추천은 고정 버튼으로 대체


def test_버튼을_누르면_해당_FAQ로_답한다(settings):
    ctx = _ctx(settings)
    out = _say(ctx, "로그인이 안 돼요", "fu2")
    q = out["clarify"]["candidates"][1]["question"]
    out2 = _say(ctx, q, "fu2")
    assert out2["route"] == "faq" and out2["scenario_match"]["matched_id"] == "유무선통합관제:7"


def test_고정_버튼이_없는_FAQ는_연관_FAQ_원문을_버튼으로(settings):
    ctx = _ctx(settings)
    faq = ctx.faq
    q = faq.get("유무선통합관제:3").question
    out = _say(ctx, q, "fu3")
    assert out["route"] == "faq"
    assert "<followup" not in out["final_answer"]                      # LLM 추천은 쓰지 않는다(2026-12-10)
    assert all(c.get("faq_id") for c in (out.get("clarify") or {}).get("candidates") or [])


@pytest.mark.parametrize("scores,expect", [
    ((("유무선통합관제:5", 0.824), (LOGIN, 0.618)), "유무선통합관제:5"),    # 구체 FAQ 1위 + 포괄 2위
    (((LOGIN, 0.978), ("유무선통합관제:5", 0.923)), LOGIN),                # 포괄 1위 + 구체 2위
])
def test_포괄_FAQ와_경합하면_1위로_답한다(settings, scores, expect):
    from chatbot_demo_v2.scenario.models import MatchResult
    ctx = _ctx(settings)
    faq = ctx.faq
    (id1, s1), (id2, s2) = scores
    e1 = faq.get(id1)
    orig = (ctx.matcher.match, ctx.matcher.top_candidates)
    ctx.matcher.match = lambda norm: MatchResult(
        decision="reject_ambiguous", decision_reason="테스트", best_score=s1, second_score=s2,
        margin_observed=s1 - s2, threshold=0.80, margin_required=0.30, matched_id=id1,
        matched_question=e1.question, matched_sheet=e1.sheet, matched_row=e1.row, scale="semantic")
    ctx.matcher.top_candidates = lambda norm, k=2: [
        {"faq_id": i, "question": faq.get(i).question, "score": sc} for i, sc in scores][:k]
    try:
        out = _say(ctx, "통합관제 로그인이 안되고 관리자 선택하라고만 떠요 zz" + expect[-2:], "um_" + id1)
    finally:
        ctx.matcher.match, ctx.matcher.top_candidates = orig
    assert out["route"] == "faq" and out["scenario_match"]["matched_id"] == expect


def test_포괄_FAQ가_없는_경합은_기존대로_RAG(settings):
    from chatbot_demo_v2.scenario.models import MatchResult
    ctx = _ctx(settings)
    faq = ctx.faq
    ids = ["유무선통합관제:4", "유무선통합관제:12"]
    e1 = faq.get(ids[0])
    orig = (ctx.matcher.match, ctx.matcher.top_candidates)
    ctx.matcher.match = lambda norm: MatchResult(
        decision="reject_ambiguous", decision_reason="테스트", best_score=0.971, second_score=0.965,
        margin_observed=0.006, threshold=0.80, margin_required=0.30, matched_id=ids[0],
        matched_question=e1.question, matched_sheet=e1.sheet, matched_row=e1.row, scale="semantic")
    ctx.matcher.top_candidates = lambda norm, k=2: [
        {"faq_id": i, "question": faq.get(i).question, "score": sc} for i, sc in zip(ids, (0.971, 0.965))][:k]
    try:
        out = _say(ctx, "비밀번호를 바꾸고 싶어요 zzq", "um_none")
    finally:
        ctx.matcher.match, ctx.matcher.top_candidates = orig
    assert out["route"] == "rag3x"
