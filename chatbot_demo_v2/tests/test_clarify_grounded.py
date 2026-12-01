# -*- coding: utf-8 -*-
"""되묻기 선택지가 실제 후보와 어긋나지 않는지 (2026-12-01).

LLM 이 후보에 없는 ②를 만들고, ①조차 실제 1번과 달랐던 문제의 회귀 테스트.
"""
from __future__ import annotations

import pytest

from chatbot_demo_v2.app.dependencies import build_context
from chatbot_demo_v2.graph.nodes import (
    _build_clarify_message, _clean_clarify_lead, _is_missing_ordinal, _match_ordinal_clarify_reply,
    _parse_ordinal_reply,
)
from chatbot_demo_v2.rag.adapter_util import FakeRagAdapter
from chatbot_demo_v2.scenario.models import MatchResult

C1 = [{"faq_id": "a", "question": "질문 A"}]
C2 = C1 + [{"faq_id": "b", "question": "질문 B"}]


@pytest.mark.parametrize("text,n", [
    ("1번이요", 1), ("1", 1), ("첫 번째 거", 1), ("전자요", 1), ("2번이요.", 2), ("2번요", 2), ("두번째", 2),
    ("후자입니다", 2), ("3번", 3), ("세 번째 항목", 3),
    ("2번 교실이 안 돼요", None), ("5층 와이파이", None), ("10번", None), ("네", None), ("", None), (None, None),
])
def test_번호_응답_해석(text, n):
    assert _parse_ordinal_reply(text) == n


def test_후보_개수에_따른_선택():
    assert _match_ordinal_clarify_reply("2번이요", C2)["faq_id"] == "b"
    assert _match_ordinal_clarify_reply("2번이요", C1) is None
    assert _match_ordinal_clarify_reply("네, 맞아요", C1)["faq_id"] == "a"
    assert _match_ordinal_clarify_reply("네", C2) is None            # 2개면 무엇을 고른 것인지 알 수 없다
    assert _match_ordinal_clarify_reply("네, AP에 대해 알려주세요", C1) is None
    assert _is_missing_ordinal("2번이요", C1) and _is_missing_ordinal("3번", C2)
    assert not _is_missing_ordinal("2번이요", C2) and not _is_missing_ordinal("2번이요", [])


def test_선택지는_후보_개수만큼만():
    assert "①" not in _build_clarify_message(C1) and "②" not in _build_clarify_message(C1)
    assert "질문 A" in _build_clarify_message(C1)
    two = _build_clarify_message(C2, "불편하셨겠어요.")
    assert "① 질문 A" in two and "② 질문 B" in two and "③" not in two
    assert "③ 질문 C" in _build_clarify_message(C2 + [{"question": "질문 C"}])


@pytest.mark.parametrize("bad", [
    None, "", "말씀하신 내용이 ① A인가요, 아니면 ② B인가요?", "보내주신 단말 정보는 잘 확인했습니다.",
    "불편하셨겠어요. 빠르게 도와드릴게요.", "불편하셨겠어요.\n다음 줄", "IP 10이 안 되시는군요.", "가" * 80 + "요.",
    "AP 장비",
])
def test_부적절한_공감_문장은_버린다(bad):
    assert _clean_clarify_lead(bad) is None


def test_짧은_공감_문장은_쓴다():
    assert _clean_clarify_lead("로그인이 되지 않아 답답하셨겠어요") == "로그인이 되지 않아 답답하셨겠어요."


class _SpyLlm:
    """후보에 없는 선택지를 만들려는 LLM. 호출된 프롬프트도 남긴다."""

    def __init__(self):
        self.prompts = []

    def chat(self, prompt, model=None):
        self.prompts.append(prompt)
        return "말씀하신 내용이 ① 없는 선택지인가요, 아니면 ② 지어낸 선택지인가요?" if "감독관" in prompt else None


def _ctx(settings, n):
    llm, rag = _SpyLlm(), FakeRagAdapter()
    ctx = build_context(settings, rag_adapter=rag, llm=llm)
    es = ctx.faq.entries[:2]
    calls = []

    def match(norm):
        calls.append(norm)
        return MatchResult(
            decision="reject_low_score", decision_reason="테스트", best_score=0.80, second_score=0.1,
            margin_observed=0.7, threshold=0.90, margin_required=0.05, matched_id=es[0].id,
            matched_question=es[0].question, matched_sheet=es[0].sheet, matched_row=es[0].row)

    ctx.matcher.match = match
    ctx.matcher.top_candidates = lambda norm, k=2: [
        {"faq_id": e.id, "question": e.question, "score": 0.80 if i < n else 0.1} for i, e in enumerate(es)]
    return ctx, es, llm, rag, calls


def _say(ctx, text, tid):
    return ctx.graph.invoke({"session_id": tid, "thread_id": tid, "input_type": "text", "user_input": text},
                            {"configurable": {"thread_id": tid}})


def _payload(out):
    return out["__interrupt__"][0].value


def test_후보_1개면_LLM_없이_되묻는다(settings):
    ctx, es, llm, _, _ = _ctx(settings, 1)
    p = _payload(_say(ctx, "로그인 문제", "g1"))
    assert len(p["candidates"]) == 1 and es[0].question in p["message"]
    assert "②" not in p["message"] and not any("감독관" in x for x in llm.prompts)


def test_후보_2개면_지어낸_선택지를_쓰지_않는다(settings):
    ctx, es, _, _, _ = _ctx(settings, 2)
    m = _payload(_say(ctx, "로그인 문제", "g2"))["message"]
    assert "없는 선택지" not in m and "지어낸" not in m
    assert f"① {es[0].question}" in m and f"② {es[1].question}" in m


def test_없는_번호는_검색없이_후보를_다시_보여준다(settings):
    ctx, es, llm, rag, calls = _ctx(settings, 1)
    _say(ctx, "로그인 문제", "g3")
    n_llm, n_match = len(llm.prompts), len(calls)
    for _ in range(2):                                              # 반복해도 같다
        p = _payload(_say(ctx, "2번이요", "g3"))
        assert [c["faq_id"] for c in p["candidates"]] == [es[0].id]
        assert "1개" in p["message"] and "②" not in p["message"]
    assert rag.ask_calls == 0 and len(llm.prompts) == n_llm and len(calls) == n_match
    out = _say(ctx, "1번이요", "g3")                                 # 이어서 고르면 그 FAQ 로 답한다
    assert out["route"] == "faq" and out["scenario_match"]["matched_id"] == es[0].id


def test_재안내_뒤_해당없음은_원래_질문으로_검색(settings):
    from langgraph.types import Command
    ctx, _, _, rag, _ = _ctx(settings, 1)
    _say(ctx, "로그인 문제", "g4")
    _say(ctx, "2번이요", "g4")
    out = ctx.graph.invoke(Command(resume={"choice": "__none__"}), {"configurable": {"thread_id": "g4"}})
    assert out["route"] == "rag3x" and rag.ask_calls == 1
    assert out["standalone_question"] == "로그인 문제"


def test_후보_1개에_네_는_선택_아니요_는_원래_질문_검색(settings):
    ctx, es, _, _, _ = _ctx(settings, 1)
    _say(ctx, "로그인 문제", "g5")
    out = _say(ctx, "네", "g5")
    assert out["route"] == "faq" and out["scenario_match"]["matched_id"] == es[0].id
    ctx, _, _, rag, _ = _ctx(settings, 1)
    _say(ctx, "로그인 문제", "g6")
    out = _say(ctx, "아니요", "g6")
    assert "__interrupt__" not in out and out["route"] == "rag3x"
    assert out["standalone_question"] == "로그인 문제" and rag.ask_calls == 1


def test_되묻기가_아닐_때_번호_입력은_영향없다(settings):
    ctx, _, _, _, _ = _ctx(settings, 1)
    out = _say(ctx, "2번이요", "g7")
    assert "없는 번호" not in str(out.get("trace"))
