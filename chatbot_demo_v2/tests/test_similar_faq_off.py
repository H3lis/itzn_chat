# -*- coding: utf-8 -*-
"""되묻기 OFF(운영 설정)에서 애매한 질문 처리 (2026-12-01).

A. RAG 로 답한 뒤 가장 비슷한 FAQ 를 원문 버튼으로 최대 2개 보여 준다.
B. 후속 버튼 클릭이거나 2위가 하한 미만이면 1위 FAQ 로 답한다.
"""
from __future__ import annotations

from dataclasses import replace

import pytest

from chatbot_demo_v2.app.dependencies import build_context
from chatbot_demo_v2.graph.nodes import _similar_faq_buttons
from chatbot_demo_v2.rag.adapter_util import FakeRagAdapter
from chatbot_demo_v2.scenario.models import MatchResult

FOLLOWUP = ("<summary>요약입니다.</summary>\n<details>상세입니다.</details>\n"
            "<followup>관련된 내용으로는 프린터 설정이 있습니다. 혹시 함께 안내해 드릴까요?</followup>\n"
            "<followup_options>\n네, 프린터 설정 순서에 대해 알려주세요\n네, 케이블 교체 주기에 대해 알려주세요\n"
            "</followup_options>")


class _Llm:
    """합성 프롬프트에만 후속 추천이 달린 답변을 준다."""

    def chat(self, prompt, model=None):
        return FOLLOWUP if "<followup_options>" in prompt else None


#: 컨텍스트는 되묻기 OFF/ON 두 개만 만들어 공유한다(매번 만들면 형태소 분석기가 쌓여 프로세스가 중단된다).
_SHARED: dict = {}


def _ctx(settings, scores, *, clarify=False, decision="reject_ambiguous"):
    if clarify not in _SHARED:
        rag = FakeRagAdapter()
        s = replace(settings, clarify_enabled=clarify, grader_enabled=False)
        c = build_context(s, rag_adapter=rag, llm=_Llm())
        _SHARED[clarify] = (c, rag, c.matcher.match, c.matcher.top_candidates)
    ctx, rag, _, _ = _SHARED[clarify]
    rag.ask_calls = 0
    es = ctx.faq.entries[:len(scores)]

    def match(norm):
        return MatchResult(
            decision=decision, decision_reason="테스트", best_score=scores[0],
            second_score=scores[1] if len(scores) > 1 else 0.0, margin_observed=0.0, threshold=0.80,
            margin_required=0.30, matched_id=es[0].id, matched_question=es[0].question,
            matched_sheet=es[0].sheet, matched_row=es[0].row, scale="semantic")

    ctx.matcher.match = match
    ctx.matcher.top_candidates = lambda norm, k=2: [
        {"faq_id": e.id, "question": e.question, "score": sc} for e, sc in zip(es, scores)][:k]
    return ctx, es, rag


@pytest.fixture(scope="module", autouse=True)
def _release_shared():
    yield
    _SHARED.clear()


def _say(ctx, text, tid):
    return ctx.graph.invoke({"session_id": tid, "thread_id": tid, "input_type": "text", "user_input": text},
                            {"configurable": {"thread_id": tid}})


def _buttons(out):
    return [c["question"] for c in ((out.get("clarify") or {}).get("candidates") or [])]


@pytest.fixture
def s35(settings):
    return replace(settings, clarify_min_score=0.35)


# ---------- A ----------
@pytest.mark.parametrize("decision", ["reject_ambiguous", "reject_low_score"])
def test_RAG_답변_뒤_상위_FAQ_두개를_원문으로_보여준다(s35, decision):
    ctx, es, rag = _ctx(s35, [0.97, 0.96, 0.9], decision=decision)
    out = _say(ctx, "애매한 질문", "a1_" + decision)
    assert out["route"] == "rag3x" and rag.ask_calls == 1
    assert _buttons(out) == [es[0].question, es[1].question]      # 1위 포함, LLM 추천은 밀려남
    assert "<followup" not in out["final_answer"]
    assert "요약입니다." in out["final_answer"] and "상세입니다." in out["final_answer"]


def test_현재_질문과_비슷해도_빠지지_않는다(s35):
    ctx, es, _ = _ctx(s35, [0.97, 0.96])
    out = _say(ctx, es[0].question.rstrip("?.!") + " 좀", "a2")
    assert es[0].question in _buttons(out)


def test_FAQ_한개면_남은_자리는_LLM_추천으로_채운다(s35):
    ctx, es, _ = _ctx(s35, [0.60, 0.10], decision="reject_low_score")
    assert _buttons(_say(ctx, "애매한 질문", "a3")) == [es[0].question, "네, 프린터 설정 순서에 대해 알려주세요"]


def test_하한_미만이면_LLM_추천만_버튼으로_쓴다(s35):
    ctx, _, _ = _ctx(s35, [0.20, 0.10], decision="reject_low_score")
    out = _say(ctx, "무관한 질문", "a4")
    assert "<followup" not in out["final_answer"]
    assert _buttons(out) == ["네, 프린터 설정 순서에 대해 알려주세요", "네, 케이블 교체 주기에 대해 알려주세요"]


def test_이미_보여준_FAQ는_다음_턴에_다시_권하지_않는다(s35):
    ctx, es, _ = _ctx(s35, [0.97, 0.96])
    _say(ctx, "애매한 질문", "a5")
    assert not set(_buttons(_say(ctx, "다른 애매한 질문", "a5"))) & {es[0].question, es[1].question}


def test_보여준_버튼을_누르면_그_FAQ로_답한다(s35):
    ctx, es, rag = _ctx(s35, [0.97, 0.96])
    q = _buttons(_say(ctx, "애매한 질문", "a6"))[1]
    ctx.matcher.match = _SHARED[False][2]                          # 실제 매칭으로 되돌려 버튼 원문을 보낸다
    ctx.matcher.top_candidates = _SHARED[False][3]
    out = _say(ctx, q, "a6b")
    assert out["route"] == "faq" and out["scenario_match"]["matched_id"] == es[1].id


def test_미해결로_판정된_FAQ와_이미_다룬_FAQ는_제외한다(s35):
    ctx, es, _ = _ctx(s35, [0.97, 0.96])
    acc = {"decision": "accept", "matched_id": es[0].id, "scale": "semantic"}
    assert [c["faq_id"] for c in _similar_faq_buttons(ctx.matcher, "q", acc, s35, [])] == [es[1].id]
    amb = {"decision": "reject_ambiguous", "matched_id": es[0].id, "scale": "semantic"}
    assert [c["faq_id"] for c in _similar_faq_buttons(ctx.matcher, "q", amb, s35, [es[1].id])] == [es[0].id]


# ---------- B ----------
def test_후속_버튼이면_1위_FAQ로_답한다(s35):
    ctx, es, rag = _ctx(s35, [0.979, 0.921])
    out = _say(ctx, "네, 일부 교실의 AP 상태에 대해 알려주세요", "b1")
    assert out["route"] == "faq" and out["scenario_match"]["matched_id"] == es[0].id and rag.ask_calls == 0


def test_2위가_하한_미만이면_1위_FAQ로_답한다(s35):
    ctx, es, _ = _ctx(s35, [0.85, 0.20])
    out = _say(ctx, "애매한 질문", "b2")
    assert out["route"] == "faq" and out["scenario_match"]["matched_id"] == es[0].id


def test_후속_버튼이라도_점수가_낮으면_RAG(s35):
    ctx, _, rag = _ctx(s35, [0.60, 0.10], decision="reject_low_score")
    assert _say(ctx, "네, 일부 교실의 AP 상태에 대해 알려주세요", "b3")["route"] == "rag3x" and rag.ask_calls == 1


def test_일반_질문의_1_2위_경합은_RAG(s35):
    ctx, _, _ = _ctx(s35, [0.971, 0.964])
    assert _say(ctx, "비밀번호를 바꾸고 싶어요", "b4")["route"] == "rag3x"


# ---------- 되묻기 ON 은 그대로 ----------
def test_되묻기를_켜면_기존처럼_되묻는다(s35):
    ctx, es, rag = _ctx(s35, [0.97, 0.96], clarify=True)
    out = _say(ctx, "애매한 질문", "c1")
    assert out["__interrupt__"][0].value["candidates"][0]["faq_id"] == es[0].id and rag.ask_calls == 0
