# -*- coding: utf-8 -*-
"""후속 추천 버튼 품질 (2026-12-10, 개선계획 5단계).

사례는 모두 되묻기 OFF 파일럿(44세션)에서 실제로 나온 버튼이다.
"""
from __future__ import annotations

from dataclasses import replace

import pytest

from chatbot_demo_v2.app.dependencies import build_context
from chatbot_demo_v2.graph.nodes import (
    _clean_llm_followup,
    _is_duplicate_topic,
    _llm_followup_options,
    _repeats_body,
)
from chatbot_demo_v2.rag.adapter_util import FakeRagAdapter


# ---------- LLM 버튼 문구 검사 ----------
@pytest.mark.parametrize("raw", [
    "네, [구체적인 기기/시스템명을 포함한 연관 주제]에 대해 알려주세요",              # 프롬프트 틀 노출
    "네, 스쿨넷 이용관리시스템에 로그인해서 '이용신청현황 > 신청서 내역 조회'로 들어가시면 소속 학교가 "
    "등록한 신청서 목록과 처리 상태를 볼 수 있어요. '...'와 같은 내용을 확인해 보세요에 대해 알려주세요",
    "네, 일부 교실만 느려지는 것 같은데, 그 교실의 AP 상태를 확인해 보시면 권장합니다에 대해 알려주세요",
    "네, 특정 교실의 AP 상태를 확인해 보시면 좋겠습니다에 대해 알려주세요",
    "네, AP관리 메뉴에 들어가주세요에 대해 알려주세요",
    "네, AP모니터링에서 실시간 AP조회를 해보세요에 대해 알려주세요",
    "네, 이 부분에 대해 알려주세요",
    "",
])
def test_쓸_수_없는_버튼은_버린다(raw):
    assert _clean_llm_followup(raw) == ""


@pytest.mark.parametrize("raw,expect", [
    ("네, PoE 스위치에 대해 알려주세요", "네, PoE 스위치에 대해 알려주세요"),
    ("네, [네트워크 장애 해결 방법]에 대해 알려주세요", "네, 네트워크 장애 해결 방법에 대해 알려주세요"),
    ("- PoE 인젝터", "네, PoE 인젝터에 대해 알려주세요"),
    ("네, 스쿨넷이 무엇인가요에 대해 알려주세요", "스쿨넷이 무엇인가요?"),           # 질문형은 질문 그대로
    ("네, 회선 증속 기준은 어떻게 되나요에 대해 알려주세요", "회선 증속 기준은 어떻게 되나요?"),
])
def test_쓸_수_있는_버튼은_형식을_고친다(raw, expect):
    assert _clean_llm_followup(raw) == expect


def test_followup_options_가_없으면_안내_문장에서_주제를_뽑는다():
    ans = ("<summary>요약</summary><followup>관련된 내용으로는 무선 AP의 상태 확인 방법이나 "
           "SWIMS 연동 관련 조치 사항과 같은 내용이 있습니다. 혹시 함께 안내해 드릴까요?</followup>")
    assert _llm_followup_options(ans) == ["네, 무선 AP의 상태 확인 방법에 대해 알려주세요",
                                          "네, SWIMS 연동 관련 조치 사항에 대해 알려주세요"]


def test_이미_물은_주제는_질문형으로_바꿔도_중복으로_본다():
    # PILOT_DS4A: 1턴 "스쿨넷이 뭐예요?…" → 2턴에서 "스쿨넷이 무엇인가요" 추천
    assert _is_duplicate_topic("스쿨넷이 무엇인가요?", ["스쿨넷이 뭐예요? 우리 학교 와이파이랑 같은 건가요?"])


def test_본문에서_설명한_주제는_다시_권하지_않는다():
    body = "<details>AP는 PoE 스위치에서 전원을 받습니다. 콘센트가 없어도 됩니다.</details>"
    assert _repeats_body("네, PoE 스위치에 대해 알려주세요", body)
    assert not _repeats_body("네, PoE 인젝터에 대해 알려주세요", body)


# ---------- 그래프: FAQ 답변은 LLM 추천 대신 연관 FAQ 원문 ----------
GARBAGE = ("<summary>요약입니다.</summary>\n"
           "<followup>네, AP관리 메뉴에 들어가주세요.</followup>\n"
           "<followup_options>\n네, AP관리 메뉴에 들어가주세요에 대해 알려주세요\n"
           "네, [구체적인 기기/시스템명을 포함한 연관 주제]에 대해 알려주세요\n</followup_options>")


class _Llm:
    def chat(self, prompt, model=None):
        return GARBAGE if "<summary>" in prompt else None


_SHARED: dict = {}


@pytest.fixture(scope="module", autouse=True)
def _release_shared():
    yield
    _SHARED.clear()


def _ctx(settings):
    if not _SHARED:
        s = replace(settings, clarify_enabled=False, grader_enabled=False)
        _SHARED["v"] = build_context(s, rag_adapter=FakeRagAdapter(), llm=_Llm())
    return _SHARED["v"]


def test_FAQ_답변은_LLM_버튼을_쓰지_않고_연관_FAQ_원문을_쓴다(settings):
    ctx = _ctx(settings)
    e = next(x for x in ctx.faq.entries if not x.followup_ids)
    tid = "fq1"
    cands = [{"faq_id": x.id, "question": x.question, "score": sc}
             for x, sc in zip([y for y in ctx.faq.entries if y.id != e.id][:3], (0.9, 0.8, 0.1))]
    orig = ctx.matcher.top_candidates
    ctx.matcher.top_candidates = lambda norm, k=2: cands[:k]
    try:
        out = ctx.graph.invoke({"session_id": tid, "thread_id": tid, "input_type": "text", "user_input": e.question},
                               {"configurable": {"thread_id": tid}})
    finally:
        ctx.matcher.top_candidates = orig
    assert out["route"] == "faq"
    assert "<followup" not in out["final_answer"] and "AP관리 메뉴" not in str(out.get("clarify"))
    assert [c["faq_id"] for c in out["clarify"]["candidates"]] == [cands[0]["faq_id"], cands[1]["faq_id"]]


def test_대화_기억에는_보여준_버튼을_번호와_함께_남긴다(settings):
    # "2번이요" 해석용(파일럿 CL_DS3B 2턴). 재작성 프롬프트는 번호 선택·긍정 대답일 때만 쓴다.
    ctx = _ctx(settings)
    e = next(x for x in ctx.faq.entries if not x.followup_ids)
    tid = "fq2"
    others = [y for y in ctx.faq.entries if y.id != e.id][:2]
    orig = ctx.matcher.top_candidates
    ctx.matcher.top_candidates = lambda norm, k=2: [
        {"faq_id": x.id, "question": x.question, "score": 0.9} for x in others][:k]
    try:
        out = ctx.graph.invoke({"session_id": tid, "thread_id": tid, "input_type": "text", "user_input": e.question},
                               {"configurable": {"thread_id": tid}})
    finally:
        ctx.matcher.top_candidates = orig
    mem = out["messages"][-1].content
    assert f"<buttons>\n1. {others[0].question}\n2. {others[1].question}\n</buttons>" in mem
    assert "<buttons>" not in out["final_answer"]
    assert "<buttons>" in ctx.prompts.load("contextualize").template
