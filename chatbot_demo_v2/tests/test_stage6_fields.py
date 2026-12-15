# -*- coding: utf-8 -*-
"""개선계획 6단계: 측정 필드와 범위 밖 거절 문구 (2026-12-14).

- 응답에 faq_id(FAQ로 답했을 때), evidence[].document_id(색인 doc_slug)를 넣는다.
- 되묻기 응답(JSON·SSE)에도 timings 를 넣는다.
- 네트워크와 무관한 질문은 지원센터 번호 대신 담당 부서 문의를 안내한다.
"""
from __future__ import annotations

import json
from dataclasses import replace

import pytest
from fastapi.testclient import TestClient

from chatbot_demo_v2.app.dependencies import build_context
from chatbot_demo_v2.app.main import create_app
from chatbot_demo_v2.graph.nodes import ABSTAIN_MESSAGE, OUT_OF_SCOPE_MESSAGE
from chatbot_demo_v2.rag.adapter_util import FakeRagAdapter, normalize_rag_result
from chatbot_demo_v2.scenario.models import MatchResult

REFUSAL = "제공된 근거에서 확인할 수 없습니다."


class _GateLlm:
    """도메인 게이트 프롬프트에만 정해진 판정을 돌려준다. 나머지 LLM 호출은 미응답."""

    def __init__(self, verdict: str | None):
        self.verdict = verdict
        self.gate_calls = 0

    def chat(self, prompt, model=None):
        if "담당 범위에 해당하는지" in prompt:
            self.gate_calls += 1
            return self.verdict
        return None


def _match_fn(entry, best, decision="reject_low_score", second=0.0):
    def match(norm):
        return MatchResult(
            decision=decision, decision_reason="테스트", best_score=best, second_score=second,
            margin_observed=best - second, threshold=0.80, margin_required=0.30,
            matched_id=entry.id, matched_question=entry.question,
            matched_sheet=entry.sheet, matched_row=entry.row, scale="semantic")
    return match


def _abstain_ctx(settings, verdict, best):
    rag = FakeRagAdapter({
        "run_id": "r", "final_answer": "", "answer_path": "none", "confidence": "abstain",
        "verification": {"abstain": True}, "evidence": [], "metrics": {}, "selected_pages": [],
        "evidence_grades": []})
    llm = _GateLlm(verdict)
    s = replace(settings, clarify_enabled=False, grader_enabled=False, web_search_enabled=False)
    ctx = build_context(s, rag_adapter=rag, llm=llm)
    e0 = ctx.faq.entries[0]
    ctx.matcher.match = _match_fn(e0, best)
    ctx.matcher.top_candidates = lambda norm, k=2: [{"faq_id": e0.id, "question": e0.question, "score": best}]
    return ctx, llm


def _say(ctx, text, tid):
    return ctx.graph.invoke({"session_id": tid, "thread_id": tid, "input_type": "text", "user_input": text},
                            {"configurable": {"thread_id": tid}})


# ── 범위 밖 거절 문구 ─────────────────────────────────────────────
def test_범위_밖_보류는_담당_부서_문의로_안내한다(settings):
    ctx, llm = _abstain_ctx(settings, "OUT_OF_DOMAIN", best=0.0)
    out = _say(ctx, "다음 주 급식 디저트가 뭐예요?", "oos-1")
    assert out["route"] == "abstain"
    assert out["final_answer"] == OUT_OF_SCOPE_MESSAGE
    assert "1899-0979" not in out["final_answer"]
    assert out["source_meta"] == {"type": "abstain", "scope": "out_of_domain"}
    assert llm.gate_calls == 1


def test_범위_안_보류는_기존_안내를_유지한다(settings):
    ctx, llm = _abstain_ctx(settings, "IN_DOMAIN", best=0.0)
    out = _say(ctx, "교실 AP 펌웨어 버전은 어디서 봐요?", "oos-2")
    assert out["final_answer"] == ABSTAIN_MESSAGE
    assert out["source_meta"] == {"type": "abstain"}


def test_판정_불가면_기존_안내를_유지한다(settings):
    ctx, _ = _abstain_ctx(settings, None, best=0.0)
    out = _say(ctx, "아무 질문", "oos-3")
    assert out["final_answer"] == ABSTAIN_MESSAGE


def test_FAQ_점수가_하한_이상이면_판정_LLM을_부르지_않는다(settings):
    ctx, llm = _abstain_ctx(settings, "OUT_OF_DOMAIN", best=0.2)
    out = _say(ctx, "스쿨넷 회선 관련 질문", "oos-4")
    assert out["final_answer"] == ABSTAIN_MESSAGE
    assert llm.gate_calls == 0


def test_하한을_0으로_두면_끈다(settings):
    ctx, llm = _abstain_ctx(replace(settings, out_of_scope_max_faq_score=0.0), "OUT_OF_DOMAIN", best=0.0)
    out = _say(ctx, "급식 메뉴 알려주세요", "oos-5")
    assert out["final_answer"] == ABSTAIN_MESSAGE
    assert llm.gate_calls == 0


# ── 측정 필드 ────────────────────────────────────────────────────
def test_evidence에_문서_ID가_들어간다():
    raw = {"final_answer": "답", "evidence": [
        {"document_name": "가이드.pdf", "doc_slug": "5-c9ff266c", "page_number": 11},
        {"document_name": "옛날.pdf", "page_number": 2}]}
    out = normalize_rag_result(raw, "run", lambda item, rank: {})
    assert out["evidence"][0]["document_id"] == "5-c9ff266c"
    assert out["evidence"][1]["document_id"] is None
    assert out["evidence"][0]["document_name"] == "가이드.pdf"   # 기존 필드 유지


def _clarify_ctx(settings):
    ctx = build_context(settings, rag_adapter=FakeRagAdapter(), llm=_GateLlm(None))
    e0, e1 = ctx.faq.entries[0], ctx.faq.entries[1]
    ctx.matcher.match = _match_fn(e0, 0.85, decision="reject_ambiguous", second=0.84)
    ctx.matcher.top_candidates = lambda norm, k=2: [
        {"faq_id": e0.id, "question": e0.question, "score": 0.85},
        {"faq_id": e1.id, "question": e1.question, "score": 0.84}]
    return ctx, e0


def test_되묻기_JSON_응답에_timings가_있고_FAQ_답변에는_faq_id가_있다(settings):
    ctx, e0 = _clarify_ctx(settings)
    with TestClient(create_app(ctx)) as c:
        b1 = c.post("/api/chat", json={"message": "애매한 질문"}).json()
        assert b1["type"] == "clarify"
        assert b1["timings"]["total_s"] >= 0
        assert b1["elapsed_seconds"] == b1["timings"]["total_s"]
        assert b1["faq_id"] is None
        b2 = c.post("/api/chat", json={"session_id": b1["session_id"],
                                       "clarify_response": {"choice": e0.id}}).json()
        assert b2["answer_source"] == "faq_match"
        assert b2["faq_id"] == e0.id


def test_되묻기_SSE_이벤트에도_timings가_있다(settings):
    ctx, _ = _clarify_ctx(settings)
    with TestClient(create_app(ctx)) as c:
        r = c.post("/api/chat/stream", json={"message": "애매한 질문"})
        events = [blk for blk in r.text.split("\n\n") if blk.startswith("event: clarify")]
        assert events, r.text[:300]
        data = json.loads(events[0].split("data: ", 1)[1])
        assert data["timings"]["total_s"] >= 0


def test_RAG_답변에는_faq_id가_없다(settings):
    rag = FakeRagAdapter({"run_id": "r", "final_answer": "AP는 PoE 스위치에 연결합니다.", "answer_path": "text",
                          "confidence": "high", "verification": {"abstain": False}, "metrics": {},
                          "evidence": [{"rank": 1, "document_id": "5-c9ff266c", "document_name": "가이드.pdf",
                                        "page_number": 3}],
                          "selected_pages": [], "evidence_grades": []})
    s = replace(settings, clarify_enabled=False, grader_enabled=False)
    ctx = build_context(s, rag_adapter=rag, llm=_GateLlm(None))
    ctx.matcher.match = _match_fn(ctx.faq.entries[0], 0.1)
    ctx.matcher.top_candidates = lambda norm, k=2: []
    with TestClient(create_app(ctx)) as c:
        b = c.post("/api/chat", json={"message": "AP는 어디에 연결해요?"}).json()
    assert b["route"] == "rag3x"
    assert b["faq_id"] is None
    assert b["evidence"][0]["document_id"] == "5-c9ff266c"
