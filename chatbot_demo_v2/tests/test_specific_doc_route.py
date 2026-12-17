# -*- coding: utf-8 -*-
"""구체 값·문서 내용 질문은 되묻기 구간이어도 문서 검색으로 먼저 보낸다 (2026-12-17).

본시험 되묻기 ON 에서 DS-5A 문서 질문 4개가 되묻기로 빠졌다(OFF 에서는 문서 검색으로 답했다).
"""
from __future__ import annotations

from dataclasses import replace

import pytest

from chatbot_demo_v2.app.dependencies import build_context
from chatbot_demo_v2.graph.routing import decide_route, is_specific_doc_question
from chatbot_demo_v2.rag.adapter_util import FakeRagAdapter
from chatbot_demo_v2.scenario.models import MatchResult


@pytest.mark.parametrize("q", [
    "IPv4 주소는 몇 비트이고 각 자리에는 어떤 범위의 숫자가 들어가나요?",
    "'방화벽 접속' 방식을 쓰는 교육청은 어디어디인가요?",
    "자가진단 체크리스트에서 느릴 때 하는 점검 단계를 알려 주세요.",
    "5단계 500M 요금은 4단계보다 얼마나 내렸나요?",
    "학내망 가이드에서 교실당 권장 케이블 수량은?",
    "조치가이드 표에서 두 증상의 조치 차이는?",
])
def test_구체_값_질문(q):
    assert is_specific_doc_question(q)


@pytest.mark.parametrize("q", [
    "PoE스위치랑 집선스위치는 각각 무슨 일을 하는거예요?",     # FAQ 질문('각각'은 신호가 아니다)
    "천장 AP 파란불 빨간불이 각각 무슨 상태예요?",
    "와이파이가 자꾸 끊겨요.",
    "회선 신청 관련해서 하나 여쭤볼게요.",
    "",
    None,
])
def test_구체_값_질문이_아님(q):
    assert not is_specific_doc_question(q)


def _st(text, decision="reject_low_score", best=0.5):
    return {"input_type": "text", "user_input": text,
            "scenario_match": {"decision": decision, "best_score": best, "scale": "semantic"}}


@pytest.mark.parametrize("decision", ["reject_low_score", "reject_ambiguous"])
def test_되묻기_구간의_구체_값_질문은_문서_검색(decision):
    route, reason = decide_route(_st("IPv4 주소는 몇 비트인가요?", decision), clarify_enabled=True, clarify_min_score=0.35)
    assert route == "rag3x" and "문서 검색" in reason
    assert decide_route(_st("와이파이가 이상해요", decision), clarify_enabled=True, clarify_min_score=0.35)[0] == "clarify"


def test_FAQ_채택과_되묻기_OFF는_그대로():
    assert decide_route(_st("케이블 최대 몇 m까지?", "accept", 0.99), clarify_enabled=True)[0] == "faq"
    assert decide_route(_st("IPv4 주소는 몇 비트인가요?"), clarify_enabled=False)[0] == "rag3x"
    # 되묻기 하한 미만은 원래 문서 검색
    assert decide_route(_st("IPv4 주소는 몇 비트인가요?", best=0.2), clarify_enabled=True, clarify_min_score=0.35)[0] == "rag3x"


# ---------- 그래프: 되묻기 ON 에서 문서 검색 뒤 비슷한 FAQ 버튼 ----------
_SHARED: dict = {}


@pytest.fixture(scope="module", autouse=True)
def _release_shared():
    yield
    _SHARED.clear()


def test_문서_검색으로_보낸_뒤_비슷한_FAQ를_버튼으로(settings):
    if not _SHARED:
        s = replace(settings, clarify_enabled=True, clarify_min_score=0.35, grader_enabled=False)
        _SHARED["ctx"] = build_context(s, rag_adapter=FakeRagAdapter(), llm=None)
    ctx = _SHARED["ctx"]
    es = ctx.faq.entries[:2]

    def match(norm):
        return MatchResult(decision="reject_low_score", decision_reason="테스트", best_score=0.6, second_score=0.55,
                           margin_observed=0.05, threshold=0.80, margin_required=0.30, matched_id=es[0].id,
                           matched_question=es[0].question, matched_sheet=es[0].sheet, matched_row=es[0].row,
                           scale="semantic")

    ctx.matcher.match = match
    ctx.matcher.top_candidates = lambda norm, k=2: [
        {"faq_id": e.id, "question": e.question, "score": sc} for e, sc in zip(es, (0.6, 0.55))][:k]
    tid = "spec-1"
    out = ctx.graph.invoke({"session_id": tid, "thread_id": tid, "input_type": "text",
                            "user_input": "5단계 요금은 4단계보다 얼마나 내렸고 인하율은 몇 %인가요?"},
                           {"configurable": {"thread_id": tid}})
    assert out.get("route") in ("rag3x", "abstain")
    assert out.get("clarify_bypassed") is True
    assert [c["faq_id"] for c in (out.get("clarify") or {}).get("candidates") or []] == [es[0].id, es[1].id]
