# -*- coding: utf-8 -*-
"""엔진이 '확인할 수 없음'이라고 한 답을 합성이 뒤집지 않는지 (2026-12-01).

"새로운 AP를 설치하고 싶어": 초안은 "제공된 근거에서 확인할 수 없습니다."였고 primary 근거가 0개였는데
합성 단계가 장애조치표의 'AP 교체' 문장으로 답을 만들었다.
"""
from __future__ import annotations

from dataclasses import replace

import pytest

from chatbot_demo_v2.app.dependencies import build_context
from chatbot_demo_v2.graph.nodes import ABSTAIN_MESSAGE
from chatbot_demo_v2.graph.routing import evaluate_rag_result
from chatbot_demo_v2.rag.adapter_util import FakeRagAdapter, normalize_rag_result

REFUSAL = "제공된 근거에서 확인할 수 없습니다."
PARTIAL = ("* 100km 이내: 1,818,000원\n* 200km 이내: 2,181,000원\n"
           "* 제주특별자치도교육청: 제공된 근거에서 확인할 수 없습니다.")


def _g(*grades):
    return [{"document_name": "d.pdf", "page_number": i + 1, "grade": g} for i, g in enumerate(grades)]


def _rag(answer=REFUSAL, grades=None, abstain=True):
    r = {"confidence": "abstain" if abstain else "high", "answer_path": "text", "final_answer": answer,
         "verification": {"abstain": abstain}}
    if grades is not None:
        r["evidence_grades"] = grades
    return {"rag_result": r}


@pytest.mark.parametrize("grades", [_g("supporting", "supporting"), _g("irrelevant"), _g("supporting", "irrelevant")])
def test_거절_초안에_primary가_없으면_보류(grades):
    route, reason, warns = evaluate_rag_result(_rag(grades=grades), web_enabled=False,
                                               web_scope="in_domain_unresolved")
    assert route == "abstain" and warns


def test_웹검색이_켜져_있으면_웹검색으로():
    route, _, _ = evaluate_rag_result(_rag(grades=_g("supporting")), web_enabled=True,
                                      web_scope="in_domain_unresolved")
    assert route == "web_search"


@pytest.mark.parametrize("state", [
    _rag(PARTIAL, _g("primary", "supporting")),        # 일부만 확인 못 함(DR 요금): 정답 부분은 살린다
    _rag(REFUSAL, _g("primary")),                     # primary 가 있으면 기존대로
    _rag(REFUSAL, None),                              # 등급 정보가 없으면 기존대로
    _rag(REFUSAL, []),
    _rag("답변입니다.", _g("supporting"), abstain=False),  # 거절이 아니면 기존대로
])
def test_그_외에는_기존대로_답변(state):
    route, _, _ = evaluate_rag_result(state, web_enabled=False, web_scope="in_domain_unresolved")
    assert route == "rag3x"


def test_정규화가_등급을_전달한다():
    raw = {"final_answer": REFUSAL, "answer_path": "text", "confidence": "abstain",
           "evidence_grades": _g("supporting") + [None], "metrics": {}}
    out = normalize_rag_result(raw, "r1", copy_evidence=lambda item, rank: {})
    assert out["evidence_grades"] == _g("supporting")
    assert normalize_rag_result({"metrics": {}}, "r2", copy_evidence=lambda i, r: {})["evidence_grades"] == []


class _Llm:
    """합성을 부르면 근거 밖 답을 지어내는 LLM."""

    def __init__(self):
        self.compose_calls = 0

    def chat(self, prompt, model=None):
        if "[최종 답변]" in prompt:
            self.compose_calls += 1
            return "<summary>AP 교체는 학교가 자체 설치합니다.</summary><details>지어낸 답</details>"
        return None


#: 컨텍스트는 하나만 만들어 공유한다(테스트마다 만들면 백그라운드 스레드·형태소 분석기가 쌓여 전체 실행이 중단된다).
_SHARED: dict = {}


def _invoke(settings, grades):
    if not _SHARED:
        rag, llm = FakeRagAdapter(), _Llm()
        _SHARED["v"] = (build_context(replace(settings, grader_enabled=False), rag_adapter=rag, llm=llm), rag, llm)
    ctx, rag, llm = _SHARED["v"]
    rag._result = {
        "run_id": "r", "final_answer": REFUSAL, "answer_context": "장애조치표: AP 장비 교체시 학교 자체 설치",
        "answer_path": "text", "confidence": "abstain", "verification": {"abstain": True},
        "evidence": [], "metrics": {}, "selected_pages": [], "evidence_grades": grades}
    before = llm.compose_calls
    tid = "abs_" + "_".join(g["grade"] for g in grades)
    out = ctx.graph.invoke({"session_id": tid, "thread_id": tid, "input_type": "text",
                            "user_input": "학교에서 새로운 AP를 설치하고 싶어 zzq"},
                           {"configurable": {"thread_id": tid}})
    return out, llm.compose_calls - before


@pytest.fixture(scope="module", autouse=True)
def _release_shared():
    yield
    _SHARED.clear()


def test_그래프_근거없는_거절은_합성하지_않고_보류_안내(settings):
    out, composed = _invoke(settings, _g("supporting", "supporting"))
    assert out["route"] == "abstain" and out["final_answer"] == ABSTAIN_MESSAGE
    assert composed == 0 and "교체" not in out["final_answer"]


def test_그래프_primary가_있으면_기존대로_합성(settings):
    out, composed = _invoke(settings, _g("primary"))
    assert out["route"] == "rag3x" and composed == 1


# ---------- 2026-12-09: 부분 답변을 거절로 오판하지 않는다 ----------
from chatbot_demo_v2.graph.routing import is_full_refusal  # noqa: E402

PARTIAL_SHORT = ("제공된 근거에 따르면, 무선 AP는 일반 스위치에 연결하여 사용할 수 있습니다. 다만, 일반 스위치에 "
                 "연결하는 구체적인 방법(설정 등)에 대해서는 제공된 근거에서 확인할 수 없습니다.")


@pytest.mark.parametrize("text,full", [
    (REFUSAL, True), ("", True), (None, True), ("근거를 찾을 수 없습니다. 죄송합니다.", True),
    ("제공된 근거에서 확인할 수 없습니다.\n\n제공해주신 문서에는 해당 표가 없으며 관련 정보도 확인할 수 없습니다.", True),
    (PARTIAL_SHORT, False), (PARTIAL, False), ("AP는 PoE 스위치에 연결합니다.", False),
])
def test_초안_전체_거절_판정(text, full):
    assert is_full_refusal(text) is full


def test_짧은_부분_답변은_근거_primary가_없어도_합성한다():
    state = _rag(PARTIAL_SHORT, _g("supporting", "supporting", "irrelevant"))
    route, _, _ = evaluate_rag_result(state, web_enabled=False, web_scope="in_domain_unresolved")
    assert route == "rag3x"
