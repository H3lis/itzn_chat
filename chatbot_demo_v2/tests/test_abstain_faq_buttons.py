# -*- coding: utf-8 -*-
"""보류 안내와 함께 보여 주는 FAQ 버튼, 화면용 저신뢰 경고 문구 (2026-12-10).

보류 안내만 나오면 사용자가 다음에 할 일이 없다. 하한(0.5) 이상인 FAQ 가 있으면 버튼으로 보여 준다.
"새로운 AP를 설치하고 싶어"는 무관한 'IP 새로 받기'가 0.436 이라 버튼이 없어야 하고,
범위 밖 질문(급식·방송 앰프)은 후보 점수가 0.000 이다.
"""
from __future__ import annotations

from dataclasses import replace

import pytest

from chatbot_demo_v2.app.dependencies import build_context
from chatbot_demo_v2.graph.nodes import ABSTAIN_MESSAGE, _abstain_faq_buttons
from chatbot_demo_v2.graph.routing import LOW_CONF_WARNING, evaluate_rag_result
from chatbot_demo_v2.rag.adapter_util import FakeRagAdapter
from chatbot_demo_v2.scenario.models import MatchResult

REFUSAL = "제공된 근거에서 확인할 수 없습니다."


class _Llm:
    def chat(self, prompt, model=None):
        return None


#: 컨텍스트 하나를 공유한다(매번 만들면 형태소 분석기가 쌓여 전체 실행이 중단된다).
_SHARED: dict = {}


@pytest.fixture(scope="module", autouse=True)
def _release_shared():
    yield
    _SHARED.clear()


def _ctx(settings, scores, *, refusal=True):
    if not _SHARED:
        rag = FakeRagAdapter()
        s = replace(settings, clarify_enabled=False, grader_enabled=False, clarify_min_score=0.35,
                    similar_faq_min_score=0.5)
        _SHARED["v"] = (build_context(s, rag_adapter=rag, llm=_Llm()), rag)
    ctx, rag = _SHARED["v"]
    rag._result = {
        "run_id": "r", "final_answer": REFUSAL if refusal else "AP는 PoE 스위치에 연결합니다.",
        "answer_path": "text", "confidence": "abstain" if refusal else "low",
        "verification": {"abstain": refusal}, "evidence": [], "metrics": {}, "selected_pages": [],
        "evidence_grades": [{"document_name": "d.pdf", "page_number": 1, "grade": "supporting"}]}
    es = ctx.faq.entries[:len(scores)]

    def match(norm):
        return MatchResult(
            decision="reject_low_score", decision_reason="테스트", best_score=scores[0],
            second_score=scores[1] if len(scores) > 1 else 0.0, margin_observed=0.0, threshold=0.80,
            margin_required=0.30, matched_id=es[0].id, matched_question=es[0].question,
            matched_sheet=es[0].sheet, matched_row=es[0].row, scale="semantic")

    ctx.matcher.match = match
    ctx.matcher.top_candidates = lambda norm, k=2: [
        {"faq_id": e.id, "question": e.question, "score": sc} for e, sc in zip(es, scores)][:k]
    return ctx, es


def _say(ctx, text, tid):
    return ctx.graph.invoke({"session_id": tid, "thread_id": tid, "input_type": "text", "user_input": text},
                            {"configurable": {"thread_id": tid}})


def _buttons(out):
    return [c["faq_id"] for c in ((out.get("clarify") or {}).get("candidates") or [])]


def test_보류일_때_하한_이상_FAQ를_버튼으로_보여준다(settings):
    ctx, es = _ctx(settings, [0.62, 0.55])
    out = _say(ctx, "새 장비 신청은 어떻게 하나요 zzq", "ab1")
    assert out["route"] == "abstain" and out["final_answer"] == ABSTAIN_MESSAGE
    assert _buttons(out) == [es[0].id, es[1].id]
    assert set(_buttons(out)) <= set(out["seen_faq_ids"])           # 다음 턴에 다시 권하지 않는다


def test_하한_미만_후보는_보류에서_빼고_일반_추천으로도_넘어가지_않는다(settings):
    # AP 신규 설치 실측: 1위 'IP 새로 받기' 0.436, 2위 0.245 (일반 추천 하한 0.22 도 넘는다)
    ctx, _ = _ctx(settings, [0.436, 0.245])
    out = _say(ctx, "학교에서 새로운 AP를 설치하고 싶어 zzq", "ab2")
    assert out["route"] == "abstain" and not out.get("clarify")


def test_범위_밖_질문은_버튼이_없다(settings):
    ctx, _ = _ctx(settings, [0.0, 0.0])
    out = _say(ctx, "급식 디저트 이름 알려줘 zzq", "ab3")
    assert out["route"] == "abstain" and not out.get("clarify")


def test_하한을_넘는_후보만_보인다(settings):
    ctx, es = _ctx(settings, [0.70, 0.40])
    assert _buttons(_say(ctx, "새 장비 신청 zzq", "ab4")) == [es[0].id]


def test_답이_있어도_하한_미만_FAQ는_버튼으로_쓰지_않는다(settings):
    # 2026-12-10(5단계): RAG 답변 뒤 비슷한 FAQ 도 같은 하한(0.5)을 쓴다.
    ctx, es = _ctx(settings, [0.436, 0.40], refusal=False)
    out = _say(ctx, "AP 연결 방법 zzq", "ab5")
    assert out["route"] == "rag3x" and _buttons(out) == []
    ctx, es = _ctx(settings, [0.62, 0.40], refusal=False)
    assert _buttons(_say(ctx, "AP 연결 방법 zzq", "ab6")) == [es[0].id]


def test_하한은_설정으로_바꿀_수_있고_되묻기_하한보다_낮아지지_않는다(settings):
    class _M:
        def top_candidates(self, norm, k=2):
            return [{"faq_id": "a", "question": "A", "score": 0.45}, {"faq_id": "b", "question": "B", "score": 0.30}]

    m = {"decision": "reject_low_score", "scale": "semantic"}
    s = replace(settings, clarify_min_score=0.35)
    assert [c["faq_id"] for c in _abstain_faq_buttons(_M(), "q", m, replace(s, similar_faq_min_score=0.4), [])] == ["a"]
    assert _abstain_faq_buttons(_M(), "q", m, replace(s, similar_faq_min_score=0.5), []) == []
    assert [c["faq_id"] for c in _abstain_faq_buttons(_M(), "q", m, replace(s, similar_faq_min_score=0.1), [])] == ["a"]
    assert _abstain_faq_buttons(_M(), "q", m, replace(s, similar_faq_min_score=0.4), ["a"]) == []


# ---------- 화면에 보이는 저신뢰 경고 ----------
def test_저신뢰_경고는_사용자_말투이고_내부_용어가_없다():
    state = {"rag_result": {"confidence": "low", "answer_path": "text", "final_answer": "답변입니다.",
                            "verification": {"abstain": False}}}
    route, _, warns = evaluate_rag_result(state, web_enabled=False, web_scope="in_domain_unresolved")
    assert route == "rag3x" and warns == [LOW_CONF_WARNING]
    assert "RAG" not in LOW_CONF_WARNING and "1899-0979" in LOW_CONF_WARNING
