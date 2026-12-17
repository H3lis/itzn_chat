"""순수 분기 함수(부작용 없음). LangGraph 조건부 엣지에서 사용.

FastAPI 에는 라우팅 로직을 두지 않는다 — 모든 라우팅은 여기서 결정된다.
Phase 3~4 에서 clarify/grader 분기가 추가된다.
"""

from __future__ import annotations

import re

from .state import ChatState


def select_input_kind(state: ChatState) -> str:
    """버튼 입력이면 'action', 자유 입력이면 'text'."""
    return "action" if state.get("input_type") == "action" else "text"


def select_route(state: ChatState) -> str:
    """route_decider 결과에 따라 다음 노드 선택.

    scenario/faq → scenario_answer(둘 다 결정론 저장답변), clarify → clarify_node(HITL),
    그 외 → rag3x_answer.
    """
    route = state.get("route")
    if route in ("scenario", "faq"):
        return "scenario_answer"
    if route == "clarify":
        return "clarify_node"
    return "rag3x_answer"


def select_after_eval(state: ChatState) -> str:
    """rag_result_evaluator 이후 3분기.

    web_search → 웹검색 노드 / rag3x(답변 있음) → 합성 / abstain(답변 없음) → 최종.
    """
    route = state.get("route")
    if route == "web_search":
        return "web_search_answer"
    if route == "rag3x":
        return "compose_answer"
    return "final_formatter"          # abstain — 합성할 답변이 없음


def select_after_scenario_answer(state: ChatState) -> str:
    """scenario_answer 이후: FAQ 답변만 합성 경로로(시나리오 버튼 종단답변은 원문 유지)."""
    return "compose_answer" if state.get("answer_source") == "faq_match" else "final_formatter"


def select_after_grader(state: ChatState, *, web_enabled: bool = False) -> str:
    """answer_grader 이후 3분기.

      FAQ 미해결(예산 남음)      → rag3x_answer   (에스컬레이션 사이클)
      RAG 미해결 ∧ 웹검색 ON     → web_search_answer  (마지막 보루)
      그 외                      → final_formatter

    2026-08-03 추가 — 실사용의 반려는 "빈 답변"보다 **"자료에서 확인할 수 없습니다" 류 답변**으로
    나타난다. 그 경우 rag_result_evaluator 는 답변이 있다고 보고 통과시키므로, 웹검색은
    grader 가 UNRESOLVED 를 낸 뒤에 붙어야 실제로 발동한다.
    """
    if state.get("_escalate"):
        return "rag3x_answer"
    if (web_enabled and state.get("route") == "rag3x"
            and state.get("grader_verdict") == "unresolved"):
        return "web_search_answer"
    return "final_formatter"


# 2026-12-17: 문서의 구체 값(수치·열거·특정 문서 내용)을 묻는 질문. FAQ 점수가 되묻기 구간이어도 FAQ 후보를
# 고르게 하지 않고 문서 검색으로 먼저 보낸다. 본시험 되묻기 ON 에서 DS-5A 문서 질문 4개가 되묻기로 빠졌고
# (OFF 에서는 같은 질문이 문서 검색으로 가서 답했다), 그중 "몇 비트", "어디어디", "체크리스트에서" 가 이 신호다.
# '각각'은 넣지 않는다 — "PoE스위치랑 집선스위치는 각각 무슨 일을…" 같은 FAQ 질문까지 돌렸다.
SPECIFIC_DOC_Q_RE = re.compile(
    r"몇\s*(?:비트|%|퍼센트|개|대|명|곳|년|개월|일|시간|분|초|m|미터|km|MB|GB|TB|Mbps|Gbps|기가|메가|배|회|번째|단계|"
    r"계위|구간|회선|원)"
    r"|얼마|범위|비율|어디어디|무엇무엇|누구누구"
    r"|(?:가이드라인|가이드|매뉴얼|지침|안내서|보고서|체크리스트|문서|자료|표)\s*(?:에서|에\s*(?:나온|나오는|있는|따르면))")


def is_specific_doc_question(text: str | None) -> bool:
    """문서의 구체 값(수치·범위·열거) 또는 특정 문서 내용을 묻는 질문인가."""
    return bool(text and SPECIFIC_DOC_Q_RE.search(text))


def decide_route(state: ChatState, *, clarify_enabled: bool = False,
                 clarify_min_score: float = 0.75) -> tuple[str, str]:
    """route_decider 의 핵심 결정(테스트 용이하도록 분리).

    반환: (route, reason)
      - 버튼/시나리오 액션 → "scenario"
      - 유사도 매칭 채택(exact/accept) → "faq"(결정론 저장답변)
      - 애매(reject_ambiguous) ∧ clarify 활성 ∧ 최고점수≥임계 → "clarify"(HITL 되묻기)
      - 그 외 → "rag3x"
    """
    if state.get("input_type") == "action":
        return "scenario", "버튼 선택 → 시나리오 결정론 이동"

    match = state.get("scenario_match") or {}
    decision = match.get("decision")
    best = match.get("best_score") or 0.0
    if decision in ("exact", "accept"):
        return "faq", f"모범 질답 유사도 통과({decision})"

    # 2026-07-27: 되묻기 진입을 **회색지대까지** 확장한다.
    #   기존: reject_ambiguous(1·2위 차가 작을 때)일 때만 되묻었다.
    #   문제: 점수가 애매하게 낮은(자동채택 미만·완전 무관 이상) 질문은 전부 RAG 로 직행해
    #         한 가지 해석만 골라 답했다. 발단 질문 "학교에서 새로운 ap를 설치하고 싶어" 가
    #         정확히 이 구간이다(도입신청/시스템등록/물리설치 중 무엇인지 모호).
    #   변경: clarify_min_score <= best < threshold 도 되묻기로 보낸다.
    #
    # 하한은 스케일마다 다르다 — 의미 유사도(0.40)와 문자 유사도(0.75)는 호환되지 않는다.
    # 매처가 fuzz 로 폴백하면 match["scale"] 이 "fuzz" 로 오므로 그 값을 쓴다.
    if (match.get("scale") or "fuzz") == "fuzz":
        clarify_min_score = max(clarify_min_score, 0.75)
    if clarify_enabled and best >= clarify_min_score:
        q_text = state.get("user_input") or state.get("normalized_question") or ""
        if is_specific_doc_question(q_text):
            return "rag3x", (f"구체 값·문서 내용 질문(best={round(best, 3)}) → 되묻기 대신 문서 검색")
        if decision == "reject_ambiguous":
            return "clarify", (f"애매 매칭(best={round(best, 3)}, "
                               f"margin={match.get('margin_observed')}) → 되묻기")
        if decision == "reject_low_score":
            return "clarify", (f"회색지대(best={round(best, 3)} < 임계 "
                               f"{match.get('threshold')}) → 되묻기")
    return "rag3x", f"모범 질답 미통과({decision or 'none'}) → RAG"


def select_after_clarify(state: ChatState) -> str:
    """clarify 재개 후: 사용자가 후보를 고르면 faq, '해당없음'이면 rag."""
    return "scenario_answer" if state.get("route") == "faq" else "rag3x_answer"


# 엔진 초안의 '확인할 수 없음' 문장 표지(rag3.verify._ABSTAIN_MARKERS 와 같게 유지).
_REFUSAL_MARKERS = ("확인 불가", "확인할 수 없", "제공된 근거에서 확인", "찾을 수 없", "알 수 없")
_SENTENCE_SPLIT_RE = re.compile(r"(?<=[.!?。])\s+|\n+")
_LEAD_IN_RE = re.compile(r"^(제공된\s*근거에\s*따르면|근거에\s*따르면|다만|그리고|또한)[,\s]*")


def is_full_refusal(answer: str | None) -> bool:
    """초안 전체가 '확인할 수 없음'인가. 거절 문장을 빼고 남는 내용이 없을 때만 True.

    rag3.verify.is_abstain 은 '짧고 거절 표지가 있으면' 거절로 보아,
    "AP는 일반 스위치에 연결해 사용할 수 있습니다. 다만 구체적인 방법은 확인할 수 없습니다." 같은
    부분 답변도 거절로 분류한다(2026-12-09 실측). 여기서는 문장 단위로 확인한다.
    """
    text = (answer or "").strip()
    if not text:
        return True
    rest = []
    for sent in _SENTENCE_SPLIT_RE.split(text):
        sent = sent.strip()
        if not sent or any(m in sent for m in _REFUSAL_MARKERS):
            continue
        rest.append(_LEAD_IN_RE.sub("", sent))
    return len(re.sub(r"[^가-힣A-Za-z0-9]", "", "".join(rest))) < 10


# 2026-12-10: 채팅 화면에 그대로 보이므로 사용자 말투로 쓴다(이전 문구의 'RAG'는 내부 용어).
LOW_CONF_WARNING = (
    "이 답변은 내부 자료와 질문이 정확히 맞지 않을 수 있습니다. "
    "정확한 조치는 담당 선생님이나 스쿨넷 서비스 지원센터(1899-0979)에 확인해 주세요."
)


def evaluate_rag_result(state: ChatState, *, web_enabled: bool, web_scope: str) -> tuple[str, str, list[str]]:
    """rag 결과가 답변 가능한지 판단하고 다음 route 결정.

    반환: (route, reason, warnings)
      route ∈ {"rag3x"(그대로 최종), "web_search", "abstain"}

    설계: 실제 답변이 있으면 폐기하지 않고 그대로 제시하되, 저신뢰일 때는 주의 문구만 덧붙인다.
    진짜로 답변이 비었을 때(answer_path=="none" 또는 빈 문자열)만 웹검색/보류로 보낸다.
    """
    warnings: list[str] = []
    rag = state.get("rag_result") or {}
    confidence = rag.get("confidence")
    answer_path = rag.get("answer_path")
    verification = rag.get("verification") or {}
    abstained = bool(verification.get("abstain"))
    final_answer = (rag.get("final_answer") or "").strip()

    has_answer = bool(final_answer) and answer_path not in ("none", None)

    # 2026-12-01: 엔진 초안 전체가 '확인할 수 없음'이고 질문에 직접 답하는 근거(primary)가 하나도 없으면
    # 답이 없는 것으로 본다. 그대로 두면 합성 단계가 관련 없는 근거로 새 답을 만든다
    # (예: "새로운 AP를 설치하고 싶어" → 장애조치표의 'AP 교체' 문장으로 답함).
    # 등급 정보가 없으면(구 어댑터·테스트) 기존 동작을 유지한다. 일부만 확인 못 한 답변은
    # primary 근거가 있어 여기에 걸리지 않는다(예: DR 요금 3개 중 2개 정답).
    grades = rag.get("evidence_grades") or []
    no_primary = bool(grades) and not any(g.get("grade") == "primary" for g in grades)
    if has_answer and abstained and no_primary and is_full_refusal(final_answer):
        has_answer = False
        confidence = "abstain"

    if has_answer:
        low_conf = confidence in ("abstain", "low", "unknown") or abstained
        if low_conf:
            warnings.append(LOW_CONF_WARNING)
            return (
                "rag3x",
                f"RAG 답변 제시(저신뢰 confidence={confidence}, path={answer_path})",
                warnings,
            )
        return "rag3x", f"RAG 답변 채택(confidence={confidence}, path={answer_path})", warnings

    # 답변 자체가 없음(빈 응답 / path=none) → 웹검색 가능 여부 판단
    if web_enabled and web_scope in ("in_domain_unresolved", "any_unresolved"):
        return "web_search", f"RAG 무응답(confidence={confidence}) → 웹검색", warnings

    warnings.append(
        "내부 자료(RAG)에서 답변을 찾지 못했고 웹검색이 비활성화되어 있어 답변을 보류합니다."
    )
    return "abstain", f"RAG 무응답(confidence={confidence}), 웹검색 비활성 → 보류", warnings


def parse_domain_verdict(raw: str | None) -> bool | None:
    """도메인 게이트 LLM 출력 → True(범위 안) / False(범위 밖) / None(판정 불가).

    주의: "OUT_OF_DOMAIN" 을 먼저 검사한다(부분 문자열 오탐 방지 — answer_grader 와 같은 이유).
    """
    if not raw:
        return None
    up = raw.upper()
    if "OUT_OF_DOMAIN" in up:
        return False
    if "IN_DOMAIN" in up:
        return True
    return None
