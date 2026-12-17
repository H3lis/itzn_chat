# -*- coding: utf-8 -*-
"""개선계획 4-2: 보류 판정인데 본문이 있는 답변의 표시 (2026-12-17).

confidence=abstain 인 RAG 답변은 요약 자리에 근거 부족 안내와 확인할 원문 페이지를 보이고,
원래 요약·본문은 '자세한 설명'(접힌 영역)으로 내린다. 다른 신뢰도는 그대로 둔다.
"""
from __future__ import annotations

from dataclasses import replace

from chatbot_demo_v2.app.dependencies import build_context
from chatbot_demo_v2.graph.nodes import ABSTAIN_BODY_NOTICE, hedge_abstain_answer
from chatbot_demo_v2.rag.adapter_util import FakeRagAdapter
from chatbot_demo_v2.scenario.models import MatchResult

EVIDENCE = [
    {"document_name": "★. 무선랜 구축운영 가이드라인_2023년.pdf", "page_number": 21},
    {"document_name": "★. 무선랜 구축운영 가이드라인_2023년.pdf", "page_number": 11},
    {"document_name": "★. 무선랜 구축운영 가이드라인_2023년.pdf", "page_number": 21},
    {"document_name": "★. 무선랜 구축운영 가이드라인_2023년.pdf", "page_number": 9},
    {"document_name": "★. 무선랜 구축운영 가이드라인_2023년.pdf", "page_number": 8},
    {"document_name": "(첨부)_5단계_가이드.pdf", "page_number": 4},
    {"document_name": "세번째.pdf", "page_number": 1},
]
BODY = ("<summary>\nWi-Fi를 다시 연결하세요.\n</summary>\n\n<details>\n1. 재연결 [p21].\n"
        "2. DHCP 확인 [p21].\n</details>")


def test_요약_자리에_안내와_원문_페이지가_들어간다():
    out = hedge_abstain_answer(BODY, EVIDENCE)
    summary = out.split("</summary>")[0]
    assert ABSTAIN_BODY_NOTICE in summary
    assert "확인할 원문: 「무선랜 구축운영 가이드라인 2023년」 21·11·9쪽, 「5단계 가이드」 4쪽" in summary
    assert "세번째" not in out            # 문서는 둘까지
    assert "Wi-Fi를 다시 연결하세요." not in summary


def test_원래_요약과_본문은_자세한_설명으로_내려간다():
    out = hedge_abstain_answer(BODY, EVIDENCE)
    details = out.split("<details>")[1]
    assert details.index("관련 자료 내용:\nWi-Fi를 다시 연결하세요.") < details.index("1. 재연결 [p21].")


def test_두_번_적용해도_한_번만_바뀐다():
    once = hedge_abstain_answer(BODY, EVIDENCE)
    assert hedge_abstain_answer(once, EVIDENCE) == once


def test_요약_태그가_없으면_앞에_안내를_붙인다():
    out = hedge_abstain_answer("Wi-Fi를 다시 연결하세요 [p21].", [])
    assert out == f"{ABSTAIN_BODY_NOTICE}\n\nWi-Fi를 다시 연결하세요 [p21]."


def test_후속_추천_블록은_그대로_둔다():
    body = BODY + "\n<followup>더 볼까요?</followup>"
    assert hedge_abstain_answer(body, EVIDENCE).endswith("<followup>더 볼까요?</followup>")


def _rag_ctx(settings, confidence):
    rag = FakeRagAdapter({
        "run_id": "r", "final_answer": BODY, "answer_path": "text", "confidence": confidence,
        "verification": {"abstain": confidence == "abstain", "confidence": confidence},
        "evidence": EVIDENCE[:2], "metrics": {}, "selected_pages": [],
        "evidence_grades": [{"grade": "primary"}]})
    s = replace(settings, clarify_enabled=False, grader_enabled=False, web_search_enabled=False)
    ctx = build_context(s, rag_adapter=rag, llm=None)   # LLM 없음 → 답변 재구성 없이 엔진 답 그대로
    e0 = ctx.faq.entries[0]
    ctx.matcher.match = lambda norm: MatchResult(
        decision="reject_low_score", decision_reason="테스트", best_score=0.3, second_score=0.0,
        margin_observed=0.3, threshold=0.80, margin_required=0.30, matched_id=e0.id,
        matched_question=e0.question, matched_sheet=e0.sheet, matched_row=e0.row, scale="semantic")
    ctx.matcher.top_candidates = lambda norm, k=2: []
    return ctx


def _say(ctx, text, tid):
    return ctx.graph.invoke({"session_id": tid, "thread_id": tid, "input_type": "text", "user_input": text},
                            {"configurable": {"thread_id": tid}})


def test_보류_RAG_답변은_안내형으로_표시된다(settings):
    out = _say(_rag_ctx(settings, "abstain"), "교실 와이파이가 자꾸 끊겨요", "ab-1")
    assert out["route"] == "rag3x"
    assert out["confidence"] == "abstain"
    assert out["final_answer"].startswith(f"<summary>\n{ABSTAIN_BODY_NOTICE}")
    assert "21·11쪽" in out["final_answer"]


def test_보류가_아니면_그대로다(settings):
    out = _say(_rag_ctx(settings, "high"), "교실 와이파이가 자꾸 끊겨요", "ab-2")
    assert out["route"] == "rag3x"
    assert ABSTAIN_BODY_NOTICE not in out["final_answer"]
    assert "Wi-Fi를 다시 연결하세요." in out["final_answer"].split("</summary>")[0]


def test_RAG_단계별_소요시간이_응답_timings에_실린다(settings):
    """개선계획 4-4: RAG 내부 단계 시간을 rag_<단계>_s 로 평평하게 싣는다(total 은 rag_s 와 겹쳐 뺀다)."""
    ctx = _rag_ctx(settings, "high")
    ctx.rag_adapter._result["metrics"] = {"timings_seconds": {"retrieve": 1.5, "grade": 0.7, "answer": 2.5,
                                                              "verify": 0.4, "total": 5.1}}
    out = _say(ctx, "교실 와이파이가 자꾸 끊겨요", "ab-3")
    t = out["timings"]
    assert (t["rag_retrieve_s"], t["rag_grade_s"], t["rag_answer_s"], t["rag_verify_s"]) == (1.5, 0.7, 2.5, 0.4)
    assert "rag_total_s" not in t and t["rag_s"] >= 0


def test_바깥_그래프_노드별_소요시간이_timings에_남는다(settings):
    """개선계획 4-4: 어느 단계에서 시간이 걸렸는지 알 수 있게 노드마다 node_<이름>_s 를 남긴다."""
    ctx = _rag_ctx(settings, "high")
    out = _say(ctx, "교실 와이파이가 자꾸 끊겨요", "ab-4")
    t = out["timings"]
    for node in ("normalize_input", "scenario_matcher", "rag3x_answer", "final_formatter"):
        assert t[f"node_{node}_s"] >= 0
    assert t["total_s"] >= t["node_rag3x_answer_s"]
    second = _say(ctx, "다른 질문입니다", "ab-4")         # 다음 턴은 새로 센다
    assert second["timings"]["node_normalize_input_s"] >= 0 and second["timings"] is not t
