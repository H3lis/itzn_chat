"""compose_answer(근거 종합) + answer_grader(해결도 판정·에스컬레이션 사이클).

원칙 검증: 시나리오 버튼은 합성하지 않고, 합성이 근거 밖 수치를 만들면 폐기(원문 복귀),
FAQ 미해결이면 RAG로 1회만 에스컬레이션.
"""

from __future__ import annotations

from chatbot_demo_v2.app.dependencies import build_context
from chatbot_demo_v2.config.settings import load_settings
from chatbot_demo_v2.rag.adapter_util import FakeRagAdapter


class ScriptedLlm:
    """프롬프트 내용으로 composer/grader 를 구분해 정해진 응답을 준다."""

    def __init__(self, compose=None, grade=None):
        self._compose = compose
        self._grade = grade
        self.compose_calls = 0
        self.grade_calls = 0

    def chat(self, prompt: str, *args, **kwargs):
        # answer_grader.md 에만 'UNRESOLVED' 토큰이 들어 있다.
        if "UNRESOLVED" in prompt:
            self.grade_calls += 1
            return self._grade
        self.compose_calls += 1
        return self._compose


def _settings(tmp_path, **over):
    env = {"DEMO_EVIDENCE_DIR": str(tmp_path / "ev"),
           "CONTEXTUALIZE_ENABLED": "false"}
    env.update(over)
    return load_settings(env=env)


def _text(msg, sid="s", tid="t"):
    return {"session_id": sid, "thread_id": tid, "input_type": "text", "user_input": msg}


def _cfg(tid="t"):
    return {"configurable": {"thread_id": tid}}


def _action(node_id, option_id, label, tid="t"):
    return {"session_id": "s", "thread_id": tid, "input_type": "action",
            "action_type": "scenario_option", "action_node_id": node_id,
            "selected_option_id": option_id, "action_label": label}


# ---------- compose (FAQ) ----------

def test_faq_answer_is_composed(tmp_path):
    llm = ScriptedLlm(compose="정리된 상담체 답변입니다.")
    s = _settings(tmp_path, GRADER_ENABLED="false")
    ctx = build_context(s, rag_adapter=FakeRagAdapter(), llm=llm)
    q = ctx.faq.entries[0].question
    r = ctx.graph.invoke(_text(q), _cfg())
    assert r["composed"] is True
    expected_ans = f"<summary>정리된 상담체 답변입니다.</summary>\n<details>{ctx.faq.entries[0].answer}</details>"
    assert r["final_answer"] == expected_ans
    assert r["original_answer"] == ctx.faq.entries[0].answer   # 원문 동봉
    assert llm.compose_calls == 1


def test_composer_disabled_returns_original(tmp_path):
    llm = ScriptedLlm(compose="합성되면 안 됨")
    s = _settings(tmp_path, COMPOSER_FAQ_ENABLED="false", GRADER_ENABLED="false")
    ctx = build_context(s, rag_adapter=FakeRagAdapter(), llm=llm)
    e0 = ctx.faq.entries[0]
    r = ctx.graph.invoke(_text(e0.question), _cfg())
    assert r["composed"] is False
    assert r["final_answer"] == e0.answer
    assert llm.compose_calls == 0


def test_composer_fallback_on_unsupported_number(tmp_path):
    """근거에 없는 수치를 지어내면 합성을 폐기하고 원문으로 복귀한다(LLM 0회 결정론 대조)."""
    llm = ScriptedLlm(compose="AP는 총 987654대 설치되어 있습니다.")
    s = _settings(tmp_path, GRADER_ENABLED="false")
    ctx = build_context(s, rag_adapter=FakeRagAdapter(), llm=llm)
    e0 = ctx.faq.entries[0]
    r = ctx.graph.invoke(_text(e0.question), _cfg())
    assert r["composed"] is False
    assert r["final_answer"] == e0.answer                  # 원문 유지
    assert "987654" in (r["composer_fallback"] or "")      # 폐기 사유 기록


def test_composer_allows_numbers_from_prompt_boilerplate(tmp_path):
    """프롬프트가 지시한 안내 상수(지원센터 1899-0979)를 인용해도 폐기하면 안 된다.

    실측 회귀: 이 허용이 없으면 composer_rag 프롬프트의 '스쿨넷 지원센터(1899-0979)' 지시를
    모델이 따랐을 때 1899/0979 가 '근거 밖 수치'로 오탐돼 정상 합성이 전부 폐기됐다.
    """
    llm = ScriptedLlm(
        compose="정확한 조치는 스쿨넷 서비스 지원센터(1899-0979)로 문의해 주세요."
    )
    s = _settings(tmp_path, GRADER_ENABLED="false")
    rag = FakeRagAdapter(result={
        "run_id": "r", "final_answer": "초안", "answer_context": "근거 텍스트",
        "answer_path": "text", "confidence": "high", "verification": {"abstain": False},
        "evidence": [], "metrics": {}, "selected_pages": [],
    })
    ctx = build_context(s, rag_adapter=rag, llm=llm)
    r = ctx.graph.invoke(_text("생소한 질문 zzz 45678"), _cfg())
    assert r["composed"] is True, r.get("composer_fallback")
    assert "1899-0979" in r["final_answer"]


def test_scenario_button_answer_is_not_composed(tmp_path):
    """시나리오 버튼 종단답변은 절차 안내라 원문 그대로(합성 금지)."""
    llm = ScriptedLlm(compose="합성되면 안 됨")
    s = _settings(tmp_path)
    ctx = build_context(s, rag_adapter=FakeRagAdapter(), llm=llm)
    ctx.graph.invoke(_action("root", "internet_down", "인터넷이 안 돼요"), _cfg("tb"))
    ctx.graph.invoke(_action("internet_down.situation", "school_all", "학교 전체", "tb"), _cfg("tb"))
    r = ctx.graph.invoke(_action("internet_down.all.duration", "over_15", "15분 이상", "tb"), _cfg("tb"))
    assert r["final_answer"].startswith("15분 이상")
    assert r["composed"] is False
    assert llm.compose_calls == 0


# ---------- compose (RAG) ----------

def test_rag_answer_is_composed(tmp_path):
    llm = ScriptedLlm(compose="근거를 종합한 최종 답변입니다.")
    s = _settings(tmp_path, GRADER_ENABLED="false")
    rag = FakeRagAdapter(result={
        "run_id": "r", "final_answer": "초안 답변", "answer_context": "근거 페이지 텍스트",
        "answer_path": "text", "confidence": "high", "verification": {"abstain": False},
        "evidence": [], "metrics": {}, "selected_pages": [],
    })
    ctx = build_context(s, rag_adapter=rag, llm=llm)
    r = ctx.graph.invoke(_text("코퍼스에 없는 아주 생소한 질문 zzz 12345"), _cfg())
    assert r["route"] == "rag3x"
    assert r["composed"] is True
    assert r["final_answer"] == "근거를 종합한 최종 답변입니다."


def test_rag_abstain_is_not_composed(tmp_path):
    """답변 자체가 없으면(abstain) 합성 노드를 타지 않는다."""
    llm = ScriptedLlm(compose="합성되면 안 됨")
    s = _settings(tmp_path)
    rag = FakeRagAdapter(result={
        "run_id": "r", "final_answer": "", "answer_path": "none",
        "confidence": "abstain", "verification": {"abstain": True},
        "evidence": [], "metrics": {}, "selected_pages": [],
    })
    ctx = build_context(s, rag_adapter=rag, llm=llm)
    r = ctx.graph.invoke(_text("답 못하는 질문 zzz 999"), _cfg())
    assert r["route"] == "abstain"
    assert llm.compose_calls == 0


# ---------- grader + 에스컬레이션 사이클 ----------

def test_grader_escalates_faq_to_rag_once(tmp_path):
    """FAQ 답변은 공인 모범답변이므로 answer_grader 평가를 생략하고 즉시 resolved 확정 (에스컬레이션 차단)."""
    llm = ScriptedLlm(compose=None, grade="UNRESOLVED")
    s = _settings(tmp_path, COMPOSER_FAQ_ENABLED="false", COMPOSER_RAG_ENABLED="false")
    rag = FakeRagAdapter()
    ctx = build_context(s, rag_adapter=rag, llm=llm)
    q = ctx.faq.entries[0].question
    r = ctx.graph.invoke(_text(q), _cfg())
    assert r["grader_verdict"] == "resolved"
    assert rag.ask_calls == 0                 # FAQ는 RAG로 에스컬레이션되지 않음
    assert r["answer_source"] == "faq_match"  # 최종은 FAQ 모범답변 확정
    assert llm.grade_calls == 0               # FAQ 경로는 LLM 채점 생략


def test_grader_resolved_keeps_faq_answer(tmp_path):
    llm = ScriptedLlm(compose=None, grade="RESOLVED")
    s = _settings(tmp_path, COMPOSER_FAQ_ENABLED="false")
    rag = FakeRagAdapter()
    ctx = build_context(s, rag_adapter=rag, llm=llm)
    e0 = ctx.faq.entries[0]
    r = ctx.graph.invoke(_text(e0.question), _cfg())
    assert r["grader_verdict"] == "resolved"
    assert rag.ask_calls == 0                 # 에스컬레이션 없음
    assert r["final_answer"] == e0.answer


def test_grader_disabled_no_escalation(tmp_path):
    llm = ScriptedLlm(compose=None, grade="UNRESOLVED")
    s = _settings(tmp_path, COMPOSER_FAQ_ENABLED="false", GRADER_ENABLED="false")
    rag = FakeRagAdapter()
    ctx = build_context(s, rag_adapter=rag, llm=llm)
    e0 = ctx.faq.entries[0]
    r = ctx.graph.invoke(_text(e0.question), _cfg())
    assert rag.ask_calls == 0
    assert r["final_answer"] == e0.answer
    assert llm.grade_calls == 0


def test_contextualize_bypasses_when_faq_matched(tmp_path):
    """연속 대화(2턴 이상)에서도 질문 원문이 FAQ에 매칭되면 contextualize LLM 호출을 건너뛴다."""
    calls = []

    class MockLlm:
        def chat(self, prompt: str, *args, **kwargs):
            calls.append(prompt)
            return "테스트 응답"

    s = _settings(tmp_path, CONTEXTUALIZE_ENABLED="true", COMPOSER_FAQ_ENABLED="false")
    ctx = build_context(s, rag_adapter=FakeRagAdapter(), llm=MockLlm())
    tid = "multi_turn_test"
    cfg = {"configurable": {"thread_id": tid}}

    # 1턴: 일반 질문
    ctx.graph.invoke(_text("처음 인사드립니다", tid=tid), cfg)

    # 2턴: FAQ에 있는 질문 (후속 대화)
    q = ctx.faq.entries[0].question
    r2 = ctx.graph.invoke(_text(q, tid=tid), cfg)

    # 2턴에서 contextualize 프롬프트가 호출되지 않았어야 함 (FAQ 원문 매칭으로 바이패스)
    contextualize_calls = [c for c in calls if "대화 기록" in c or "자립형 질문" in c or "contextualize" in c]
    assert len(contextualize_calls) == 0
    assert r2["route"] == "faq"


def test_faq_composer_preserves_followup_tag_and_official_details(tmp_path):
    """FAQ 합성 시 <details>에는 공식 모범답변 원문을 보존한다.

    2026-12-10(5단계): FAQ 답변의 후속 버튼은 서버가 연관 FAQ 원문으로 만든다. LLM 이 <followup> 을 내도
    본문에서 지운다(파일럿에서 답변 문장·프롬프트 틀이 버튼이 됐다).
    """
    llm = ScriptedLlm(
        compose=(
            "<summary>스쿨넷은 3개 통신사가 지역별로 제공합니다.</summary>\n"
            "<followup>관련된 내용으로는 통신사별 담당자 연락처 확인 방법과 같은 내용이 있습니다. "
            "혹시 이 부분에 대해서도 함께 안내해 드릴까요?</followup>"
        )
    )
    s = _settings(tmp_path, GRADER_ENABLED="false")
    ctx = build_context(s, rag_adapter=FakeRagAdapter(), llm=llm)
    e0 = ctx.faq.entries[0]
    r = ctx.graph.invoke(_text(e0.question), _cfg())
    assert r["composed"] is True
    assert "<summary>스쿨넷은 3개 통신사가 지역별로 제공합니다.</summary>" in r["final_answer"]
    assert f"<details>{e0.answer}</details>" in r["final_answer"]
    assert "<followup" not in r["final_answer"]
    assert all(c.get("faq_id") for c in (r.get("clarify") or {}).get("candidates") or [])


def test_rag_composer_followup_multi_turn_contextualize(tmp_path):
    """1턴 답변의 <followup> 제안 직후 2턴에서 사용자가 '네 그것도 알려주세요'라고 답하면 대화 맥락 재작성이 정상 수행된다."""
    prompts_seen = []

    class FollowupMockLlm:
        def chat(self, prompt: str, *args, **kwargs):
            prompts_seen.append(prompt)
            if "[독립 질문]" in prompt:
                return "AP 엑셀 일괄 업로드 등록 방법은 어떻게 되나요?"
            return (
                "<summary>AP 개별 등록 방법 안내입니다.</summary>\n"
                "<details>통합관제 시스템에서 추가 버튼을 눌러 등록합니다.</details>\n"
                "<followup>관련된 내용으로는 엑셀 업로드를 통한 다중 추가 방법과 같은 내용이 있습니다. "
                "혹시 엑셀 업로드 등록 방법에 대해서도 함께 안내해 드릴까요?</followup>"
            )

    s = _settings(tmp_path, CONTEXTUALIZE_ENABLED="true", GRADER_ENABLED="false")
    rag = FakeRagAdapter(result={
        "run_id": "r1",
        "final_answer": "통합관제에서 추가 기능을 통해 개별 등록하거나 엑셀 업로드로 다중 추가할 수 있습니다.",
        "answer_context": "통합관제 AP 개별 추가 및 엑셀 업로드 다중 추가 안내",
        "answer_path": "text",
        "confidence": "high",
        "verification": {"abstain": False},
        "evidence": [],
        "metrics": {},
        "selected_pages": [{"document_name": "통합관제.pdf", "page_number": 53}],
    })
    ctx = build_context(s, rag_adapter=rag, llm=FollowupMockLlm())
    tid = "followup_thread"

    # 1턴: RAG 답변 + <followup> 생성
    r1 = ctx.graph.invoke(_text("생소한 AP 신규 등록 질문 zzz", tid=tid), _cfg(tid))
    # 2026-12-10: 버튼은 clarify.candidates 로만 보내고 본문 태그는 지운다. 대화 기억에는 남긴다.
    assert "<followup>" not in r1["final_answer"]
    assert "네, 엑셀 업로드를 통한 다중 추가 방법에 대해 알려주세요" in [
        c["question"] for c in r1["clarify"]["candidates"]]
    assert "<followup>" in r1["messages"][-1].content
    assert any("[연관 참고 항목]" in p for p in prompts_seen)

    # 2턴: 사용자가 후속 제안에 긍정 응답 -> contextualize_query가 <followup> 맥락을 받아 독립 질문으로 재작성
    r2 = ctx.graph.invoke(_text("네, 방금 제안해주신 관련 내용도 이어서 자세히 안내해 주세요.", tid=tid), _cfg(tid))
    assert r2["contextualized"] is True
    assert r2["standalone_question"] == "AP 엑셀 일괄 업로드 등록 방법은 어떻게 되나요?"


def test_followup_splits_two_buttons_and_prevents_session_cycle(tmp_path):
    """<followup>의 2개 주제가 각각 개별 버튼(<followup_options>)으로 분리되고, 같은 세션에서 중복/순환 추천되지 않는다."""
    class CycleMockLlm:
        def chat(self, prompt: str, *args, **kwargs):
            return (
                "<summary>요약 답변입니다.</summary>\n"
                "<details>상세 답변입니다.</details>\n"
                "<followup>관련된 내용으로는 무선 AP의 상태 확인 방법이나 SWIMS 연동 관련 조치 사항과 같은 내용이 있습니다. "
                "혹시 무선 AP의 상세 설정이나 장애 유형별 조치 방법에 대해서도 함께 안내해 드릴까요?</followup>"
            )

    s = _settings(tmp_path, CONTEXTUALIZE_ENABLED="true", GRADER_ENABLED="false")
    rag = FakeRagAdapter(result={
        "run_id": "r_cycle",
        "final_answer": "초안 답변",
        "answer_context": "무선 AP의 상태 확인 방법 및 SWIMS 연동 관련 조치 사항 안내",
        "answer_path": "text",
        "confidence": "high",
        "verification": {"abstain": False},
        "evidence": [],
        "metrics": {},
        "selected_pages": [{"document_name": "무선랜가이드.pdf", "page_number": 22}],
    })
    ctx = build_context(s, rag_adapter=rag, llm=CycleMockLlm())
    tid = "cycle_test_thread"

    # 1턴: 2개의 개별 후속 질문 버튼이 생성되어야 함
    r1 = ctx.graph.invoke(_text("AP 신규 설치 방법 zzz", tid=tid), _cfg(tid))
    b1 = [c["question"] for c in r1["clarify"]["candidates"]]
    assert "네, 무선 AP의 상태 확인 방법에 대해 알려주세요" in b1
    assert "네, SWIMS 연동 관련 조치 사항에 대해 알려주세요" in b1

    # 2턴: 사용자가 2번째 버튼을 클릭했을 때 첫 번째 주제로 덮어써지지 않고 2번째 주제로 정확히 검색되며,
    # 이미 1턴에서 추천되었던 두 주제는 2턴 답변에서 다시 중복 추천되지 않고 제거되어야 함
    r2 = ctx.graph.invoke(_text("네, SWIMS 연동 관련 조치 사항에 대해 알려주세요", tid=tid), _cfg(tid))
    assert "SWIMS" in r2["standalone_question"]
    assert "<followup_options>" not in r2["final_answer"]
    assert not set(b1) & {c["question"] for c in (r2.get("clarify") or {}).get("candidates") or []}


def test_simple_factual_turn_skips_followup_and_unifies_clarify_candidates(tmp_path):
    """[기준 B & C] 단순 연락처/전화번호 단답형 질문에서는 <followup>과 clarify.candidates를 모두 생략하고,
    일반 질문에서 <followup>이 생성된 경우에는 clarify.candidates를 중복 생성하지 않는다."""
    llm = ScriptedLlm(
        compose=(
            "<summary>스쿨넷 지원센터 전화번호는 1899-0979입니다.</summary>\n"
            "<details>스쿨넷 서비스 지원센터 대표 번호는 1899-0979입니다.</details>\n"
            "<followup>관련된 내용으로는 장애 접수 절차와 같은 내용이 있습니다. 혹시 안내해 드릴까요?</followup>"
        )
    )
    s = _settings(tmp_path, GRADER_ENABLED="false")
    rag = FakeRagAdapter(result={
        "run_id": "r_fact",
        "final_answer": "스쿨넷 서비스 지원센터 대표 전화번호는 1899-0979입니다.",
        "answer_context": "스쿨넷 서비스 지원센터 연락처 1899-0979",
        "answer_path": "text",
        "confidence": "high",
        "verification": {"abstain": False},
        "evidence": [],
        "metrics": {},
        "selected_pages": [],
    })
    ctx = build_context(s, rag_adapter=rag, llm=llm)

    # 단답형 전화번호 질문 -> <followup> 및 clarify.candidates 모두 생략되어야 함
    r_fact = ctx.graph.invoke(_text("스쿨넷 콜센터 전화번호가 몇 번으로 되어있나요 zzz", tid="t_fact"), _cfg("t_fact"))
    assert "<followup>" not in r_fact["final_answer"]
    assert "<followup_options>" not in r_fact["final_answer"]
    assert r_fact.get("clarify") is None




