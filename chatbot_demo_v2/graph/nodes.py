"""LangGraph 메인그래프 노드 클로저 make_nodes(ctx).

각 노드는 ChatState 부분 업데이트(dict)를 반환한다. 비직렬화 객체(엔진/락)는
상태에 넣지 않고 ctx 를 통해 접근한다. 모든 라우팅 판단은 여기(+routing.py)에서 이뤄진다.

Phase 1: v1 동등(parity). rag3x_answer 는 blackbox 어댑터(ctx.rag_adapter) 호출.
Phase 2 에서 rag3x_answer 가 RAG 서브그래프 호출로 교체된다.
"""

from __future__ import annotations

import logging
import re
import time
from typing import Any, Callable

from langchain_core.messages import AIMessage, HumanMessage
from langgraph.types import Command, interrupt

from ..scenario.matcher import normalize_text
from ..scenario.tree import InvalidActionError
from .routing import LOW_CONF_WARNING, decide_route, evaluate_rag_result, parse_domain_verdict
from .state import ChatState, new_turn_defaults

logger = logging.getLogger("chatbot_demo_v2.graph.nodes")


def _format_history(messages: list, limit_chars: int = 2000) -> str:
    """최근 대화 이력을 '역할: 내용' 텍스트로(길이 상한). contextualize 프롬프트용."""
    rows = []
    for m in messages:
        role = "사용자" if isinstance(m, HumanMessage) else "상담봇"
        content = (getattr(m, "content", "") or "").strip()
        if content:
            rows.append(f"{role}: {content}")
    text = "\n".join(rows)
    return text[-limit_chars:] if len(text) > limit_chars else text


def _clarify_floor(match: dict, settings) -> float:
    """되묻기 후보 하한. 문자 유사도(fuzz) 스케일은 decide_route 와 같은 0.75 하한을 쓴다."""
    floor = float(getattr(settings, "clarify_min_score", 0.35) or 0.0)
    if (match.get("scale") or "fuzz") == "fuzz":
        floor = max(floor, 0.75)
    return floor


def _clarify_candidates(matcher, norm: str, match: dict, settings) -> list[dict]:
    """되묻기 후보: 상위 k개 중 하한 이상인 것만 (파일럿에서 0.077 짜리 무관 후보가 2번에 노출됨)."""
    if matcher is None or not norm:
        return []
    k = max(1, int(getattr(settings, "clarify_max_candidates", 2) or 2))
    try:
        cands = matcher.top_candidates(norm, k=k) or []
    except Exception as exc:  # noqa: BLE001
        logger.warning("되묻기 후보 조회 실패(%s)", type(exc).__name__)
        return []
    floor = _clarify_floor(match, settings)
    return [c for c in cands if float(c.get("score") or 0.0) >= floor]


def _resolve_without_clarify(match: dict, settings, why: str) -> tuple[str, str, dict | None]:
    """되묻지 않기로 했을 때: 1위가 자동채택 임계 이상이면 그 FAQ 로, 아니면 RAG 로 보낸다."""
    best = float(match.get("best_score") or 0.0)
    # 매처가 실제로 쓴 자동채택 임계(문자 유사도 폴백이면 0.90)를 우선한다.
    threshold = float(match.get("threshold") or settings.scenario_match_threshold)
    if match.get("matched_id") and best >= threshold:
        new_match = dict(match)
        new_match["decision"] = "accept"
        new_match["decision_reason"] = f"{why} (best={best:.3f})"
        return "faq", f"{why} → 1위 FAQ 채택", new_match
    return "rag3x", f"{why} → RAG", None


def _similar_faq_buttons(matcher, norm: str, match: dict, settings, seen_fids: list[str]) -> list[dict]:
    """되묻기를 끈 상태에서 RAG 로 답한 뒤 '비슷한 질문'으로 보여 줄 FAQ(원문, 최대 2개).

    하한은 되묻기 하한과 ``similar_faq_min_score``(기본 0.5) 중 큰 값이다(2026-12-10). 재순위 점수는
    관련 FAQ 0.6 이상, 무관 FAQ 0.1 미만으로 갈리고, 예외가 0.33~0.44 구간이었다("새로운 AP를 설치하고
    싶어" → 'IP 새로 받기' 0.436, "AP 추가 설치 신청" → '인터넷 회선 추가 신청' 0.389).
    현재 질문과의 중복 검사는 하지 않는다 — 가장 비슷한 FAQ 일수록 빠지기 때문이다(2026-12-01 실측).
    답했다가 미해결로 판정된 FAQ 와 이미 다룬 FAQ 만 제외한다.
    """
    skip = set(seen_fids or [])
    if match.get("decision") in ("exact", "accept") and match.get("matched_id"):
        skip.add(match["matched_id"])
    floor = max(_clarify_floor(match, settings), float(getattr(settings, "similar_faq_min_score", 0.5) or 0.0))
    return [c for c in _clarify_candidates(matcher, norm, match, settings)
            if c.get("faq_id") and c["faq_id"] not in skip and (c.get("question") or "").strip()
            and float(c.get("score") or 0.0) >= floor][:2]


def _abstain_faq_buttons(matcher, norm: str, match: dict, settings, seen_fids: list[str]) -> list[dict]:
    """보류 안내와 함께 보여 줄 FAQ(원문, 최대 2개). 비슷한 FAQ 버튼과 같은 하한을 쓴다.

    범위 밖 질문(급식·방송 앰프·날씨)은 후보 점수가 0.000 이라 버튼이 없다.
    """
    return _similar_faq_buttons(matcher, norm, match, settings, seen_fids)


_FOLLOWUP_BLOCK_RE = re.compile(
    r"\s*<followup>.*?</followup>|\s*<followup_options>.*?</followup_options>", re.DOTALL | re.IGNORECASE)


_CIRCLED_NUMS = "①②③④⑤⑥⑦⑧⑨"
_CLARIFY_TAIL = "아래 선택지를 눌러주시거나, 구체적인 증상을 채팅창에 편하게 말씀해 주시면 바로 안내해 드리겠습니다."
_CLARIFY_DEFAULT_LEAD = "정확한 안내를 위해 확인 부탁드립니다."


def _circled(idx: int) -> str:
    return _CIRCLED_NUMS[idx] if idx < len(_CIRCLED_NUMS) else f"{idx + 1}."


def _build_clarify_message(candidates: list[dict], lead: str | None = None) -> str:
    """되묻기 문구. 선택지(번호·내용)는 항상 실제 후보 질문 원문으로만 만든다.

    2026-12-01: LLM 이 문구 전체를 쓰면 후보에 없는 선택지를 만들어 버튼 번호와 어긋났다.
    LLM 은 첫 공감 문장(lead)만 맡는다.
    """
    questions = [(c.get("question") or "").strip() for c in candidates]
    if not questions:
        return "정확한 해결 방법을 안내해 드릴 수 있도록 현재 겪고 계신 증상이나 상황을 조금 더 구체적으로 말씀해 주시겠어요?"
    if len(questions) == 1:
        return (
            f"문의하신 내용이 혹시 **\"{questions[0]}\"**에 관한 것이 맞으신가요? "
            f"맞다면 아래 항목을 선택해 주시고, 다른 상황이라면 구체적인 증상을 편하게 입력해 주세요."
        )
    listed = ", ".join(f"**{_circled(i)} {q}**" for i, q in enumerate(questions))
    return f"{lead or _CLARIFY_DEFAULT_LEAD} 혹시 {listed} 중 어떤 내용에 가까우신가요? {_CLARIFY_TAIL}"


def _build_clarify_reprompt_message(candidates: list[dict]) -> str:
    """없는 번호를 고른 사용자에게 실제 후보를 다시 보여 준다."""
    questions = [(c.get("question") or "").strip() for c in candidates]
    if len(questions) == 1:
        return (
            f"지금 안내해 드릴 수 있는 항목은 **\"{questions[0]}\"** 1개예요. "
            f"맞으면 아래 항목을 눌러 주시고, 아니라면 증상을 조금 더 적어 주세요."
        )
    listed = ", ".join(f"**{_circled(i)} {q}**" for i, q in enumerate(questions))
    return (
        f"지금 안내해 드릴 수 있는 항목은 {len(questions)}개예요. {listed} 중에서 골라 주세요. "
        f"해당하는 항목이 없다면 증상을 조금 더 적어 주세요."
    )


# 공감 문장에 선택지·질문·하지 않은 행동('확인했습니다' 등)이 섞이면 쓰지 않는다.
_CLARIFY_LEAD_BAD_RE = re.compile(
    r"[①②③④⑤⑥⑦⑧⑨?？\n]|\d|아니면|혹은|또는|확인|점검|조치|처리|접수|조회|해결|보내\s*주신|받았"
)


def _clean_clarify_lead(raw: str | None) -> str | None:
    """LLM 공감 문장 검사. 짧은 한 문장만 통과시키고 나머지는 기본 문구로 대신한다."""
    lead = (raw or "").strip().strip('"').replace("**", "").strip()
    if not lead or len(lead) > 70 or _CLARIFY_LEAD_BAD_RE.search(lead):
        return None
    if len(re.findall(r"[.!]", lead)) > 1 or not re.search(r"[요다][.!]?$", lead):
        return None
    return lead if lead[-1] in ".!" else lead + "."


_ORDINAL_SUFFIX = r"(?:째|요|이요|이야|입니다|맞아요|맞음|할래요|선택)"
_ORDINAL_NUM_RE = re.compile(rf"^([1-9])\s*번?{_ORDINAL_SUFFIX}?$")
_ORDINAL_WORD_RE = re.compile(r"^(첫|두|세|네|다섯)\s*번째(?:\s*거|\s*항목|\s*맞아요|\s*이요)?$")
_ORDINAL_WORDS = {"첫": 1, "두": 2, "세": 3, "네": 4, "다섯": 5}
_ORDINAL_FRONT_RE = re.compile(r"^(앞\s*에\s*거|전자(요|입니다)?)$")
_ORDINAL_BACK_RE = re.compile(r"^(뒤\s*에\s*거|후자(요|입니다)?)$")
_CLARIFY_YES_RE = re.compile(r"^(네|예|응|넵|맞아요|맞습니다|맞음)(\s*,?\s*(맞아요|맞습니다|그거예요|그거요))?$")
_CLARIFY_NO_RE = re.compile(r"^(아니요|아니오|아뇨|아니|아니에요|아닙니다)(\s*,?\s*(아니에요|아닙니다|달라요))?$")


def _clarify_reply_text(text: str | None) -> str:
    return re.sub(r"[.!?\s]+$", "", (text or "").strip())


def _parse_ordinal_reply(text: str | None) -> int | None:
    """'2번이요', '두 번째 거' 같은 번호 응답을 1부터 세는 번호로 바꾼다. 번호 응답이 아니면 None."""
    cleaned = _clarify_reply_text(text)
    m = _ORDINAL_NUM_RE.match(cleaned)
    if m:
        return int(m.group(1))
    m = _ORDINAL_WORD_RE.match(cleaned)
    if m:
        return _ORDINAL_WORDS[m.group(1)]
    if _ORDINAL_FRONT_RE.match(cleaned):
        return 1
    if _ORDINAL_BACK_RE.match(cleaned):
        return 2
    return None


def _match_ordinal_clarify_reply(user_q: str, candidates: list[dict]) -> dict | None:
    """사용자가 되묻기 직후 버튼 대신 '1번이요', '두 번째 거요' 등 텍스트로 답한 경우 즉시 후보 매칭.

    후보가 1개면 '…에 관한 것이 맞으신가요?'라고 물으므로 '네'도 선택으로 본다.
    """
    if not user_q or not candidates:
        return None
    n = _parse_ordinal_reply(user_q)
    if n is not None:
        return candidates[n - 1] if n <= len(candidates) else None
    if len(candidates) == 1 and _CLARIFY_YES_RE.match(_clarify_reply_text(user_q)):
        return candidates[0]
    return None


def _is_missing_ordinal(user_q: str, candidates: list[dict]) -> bool:
    """되묻기 직후 후보에 없는 번호로 답했는지."""
    n = _parse_ordinal_reply(user_q) if candidates else None
    return n is not None and n > len(candidates)


_EXPLICIT_FOLLOWUP_BTN_RE = re.compile(
    r"^네,\s*(.+?)\s*(?:에\s*대해(?:서)?\s*|관련해서\s*|방법을\s*)?알려주세요[.!?]?$"
)
_VAGUE_FOLLOWUP_WORDS = ("방금", "관련 내용", "그것", "그거", "이 부분", "이어서 자세히", "해당 내용")

_SIMPLE_FACT_Q_RE = re.compile(
    r"(전화번호|연락처|콜센터|고객센터|헬프데스크|몇\s*번으로|어디로\s*전화|"
    r"무슨\s*약자|약자가\s*뭐|무슨\s*뜻|뜻이\s*뭐|내구연한이?\s*몇\s*년|보존\s*기간|"
    # 수량 한도(2026-12-17): "최대 몇 m까지", "몇 개까지, 몇 MB까지" — 값 하나로 끝나는 질문
    r"(?:최대|최소)\s*몇|몇\s*(?:개|m|미터|MB|GB|기가|일|년|개월|시간|분|대|명|회)?\s*(?:까지|이내|이상|이하))"
)
_MULTI_STEP_ANS_RE = re.compile(r"(?:^|\n)\s*(?:1\.|①|첫째|1단계|-\s+.*?\n\s*-\s+)", re.DOTALL)


def _is_simple_factual_turn(question: str, base_answer: str) -> bool:
    """[기준 B] 단순 연락처·약자·단답형 사실 확인 질문이면서 단문 완결형 답변인 경우 후속 질문 말풍선 생략 판별."""
    q = (question or "").strip()
    a = (base_answer or "").strip()
    if not q or not a:
        return False
    if _SIMPLE_FACT_Q_RE.search(q) and len(a) < 220 and not _MULTI_STEP_ANS_RE.search(a):
        return True
    return False


def _extract_explicit_followup_query(raw: str) -> str | None:
    """'네, 무선 AP의 상태 확인 방법에 대해 알려주세요' 형태의 명시적 후속 질문 버튼 클릭인지 판별하고 핵심 질문을 추출한다."""
    if not raw:
        return None
    s = raw.strip()
    if any(vw in s for vw in _VAGUE_FOLLOWUP_WORDS):
        return None
    m = _EXPLICIT_FOLLOWUP_BTN_RE.match(s)
    if not m:
        return None
    topic = m.group(1).strip()
    if len(topic) < 3:
        return None
    return re.sub(r"^네,\s*", "", s).strip()


def _normalize_topic_core(text: str) -> str:
    """세션 내 중복 질문/추천 비교를 위해 장식 어구를 제거한 핵심 주제 문자열을 반환한다."""
    if not text:
        return ""
    s = str(text).strip()
    s = re.sub(r"^\[선택\]\s*|^▶\s*|^네,\s*|^혹시\s*|^관련된\s*내용으로는\s*", "", s)
    s = re.sub(
        r"(에\s*대해서도\s*함께\s*안내해\s*드릴까요|에\s*대해\s*자세히\s*알려주세요|"
        r"에\s*대해서\s*알려주세요|에\s*대해\s*알려주세요|에\s*관해\s*알려주세요|"
        r"방법을\s*알려주세요|절차를\s*알려주세요|알려주세요|알려줘요|알려줘|"
        r"어떻게\s*해야\s*하나요|어떻게\s*해야해|어떻게\s*되나요|무엇인가요|뭔가요|뭐예요|뭐에요)[.!?~\s]*$",
        "",
        s,
    )
    s = re.sub(r"[^가-힣a-zA-Z0-9]", "", s).lower()
    return s


def _is_duplicate_topic(candidate: str, seen_list: list[str]) -> bool:
    """후보 질문/주제가 세션 내 이미 질문했거나 추천했던 목록(seen_list)과 중복되는지 판별한다."""
    c_core = _normalize_topic_core(candidate)
    if not c_core or len(c_core) < 2:
        return True
    c_bi = {c_core[i : i + 2] for i in range(len(c_core) - 1)} if len(c_core) >= 2 else {c_core}
    for seen in seen_list or []:
        s_core = _normalize_topic_core(seen)
        if not s_core:
            continue
        if c_core == s_core:
            return True
        if len(c_core) >= 4 and len(s_core) >= 4 and (c_core in s_core or s_core in c_core):
            return True
        s_bi = {s_core[i : i + 2] for i in range(len(s_core) - 1)} if len(s_core) >= 2 else {s_core}
        if c_bi and s_bi:
            overlap = len(c_bi & s_bi) / max(1, min(len(c_bi), len(s_bi)))
            if overlap >= 0.72:
                return True
    return False


def _format_followup_option_btn(topic: str) -> str:
    """연관 주제를 '네, [주제]에 대해 알려주세요' 버튼 문구로 정규화한다."""
    t = re.sub(r"^[-*•\d.)\s\"'`]+|[\"'`.!?]+$", "", (topic or "").strip()).strip()
    if not t:
        return ""
    if t.startswith("네,") and "알려주세요" in t:
        return re.sub(r"[.!?]+$", "", t).strip()
    t = re.sub(r"^네,\s*", "", t).strip()
    t = re.sub(
        r"\s*(?:에\s*대해(?:서)?(?:도)?|에\s*관해(?:서)?|도\s*함께)?\s*(?:안내해\s*드릴까요|알려주세요|알려줘요|알려줘)?[.!?]*$",
        "",
        t,
    ).strip()
    if not t:
        return ""
    return f"네, {t}에 대해 알려주세요"


# ---------- LLM 후속 추천 검사 (2026-12-10, 5단계) ----------
# 파일럿에서 나온 불량 버튼: 프롬프트 틀 노출("[구체적인 기기/시스템명을 포함한 연관 주제]"),
# 답변 문장 복사("…확인해 보세요에 대해 알려주세요", "AP관리 메뉴에 들어가주세요에 대해…"),
# 의문형 꼬리("스쿨넷이 무엇인가요에 대해 알려주세요").
_FOLLOWUP_TEMPLATE_RE = re.compile(r"구체적인|연관\s*주제|기기\s*/\s*시스템|시스템명|\.\.\.|…")
_FOLLOWUP_QUESTION_RE = re.compile(r"(무엇인가요|뭔가요|뭐예요|뭐에요|인가요|하나요|되나요|있나요|나요)\??$")
_FOLLOWUP_SENTENCE_END_RE = re.compile(
    r"(니다|세요|어요|아요|해요|예요|에요|까요|좋겠\S*|하십시오|보시면|보시려면|보시겠\S*)$")
_FOLLOWUP_MAX_CORE = 30


def _clean_llm_followup(option: str) -> str:
    """LLM 이 만든 후속 버튼 문구 하나를 검사한다. 쓸 수 없으면 ''.

    명사구 주제는 '네, X에 대해 알려주세요'로, 사용자 질문 형태('X는 무엇인가요')는 질문 그대로 돌려준다.
    """
    btn = _format_followup_option_btn(option)
    if not btn:
        return ""
    m = re.match(r"^네,\s*(.+?)\s*(?:에\s*대해(?:서)?\s*)?알려주세요$", btn)
    core = (m.group(1) if m else re.sub(r"^네,\s*", "", btn)).strip()
    if _FOLLOWUP_TEMPLATE_RE.search(core):
        return ""
    core = re.sub(r"[\[\]]", "", core).strip().rstrip(".!")
    if len(core) < 2 or len(core) > _FOLLOWUP_MAX_CORE or any(vw in core for vw in _VAGUE_FOLLOWUP_WORDS):
        return ""
    if _FOLLOWUP_QUESTION_RE.search(core) and "드릴" not in core:
        return core if core.endswith("?") else core + "?"
    if _FOLLOWUP_SENTENCE_END_RE.search(core):
        return ""
    return f"네, {core}에 대해 알려주세요"


def _llm_followup_options(answer: str) -> list[str]:
    """답변의 <followup_options>(없으면 <followup> 안내 문장)에서 검사를 통과한 버튼 문구."""
    blocks = re.findall(r"<followup_options>(.*?)</followup_options>", answer or "", flags=re.DOTALL | re.IGNORECASE)
    lines = [ln for blk in blocks for ln in blk.splitlines() if ln.strip()]
    if not lines:
        fu = re.search(r"<followup>(.*?)</followup>", answer or "", flags=re.DOTALL | re.IGNORECASE)
        lines = _extract_followup_options(fu.group(1), "") if fu else []
    opts: list[str] = []
    for line in lines:
        b = _clean_llm_followup(line)
        if b and not _is_duplicate_topic(b, opts):
            opts.append(b)
    return opts


def _repeats_body(option: str, body: str) -> bool:
    """버튼 주제가 이미 답변 본문에 그대로 나오는지(본문에서 설명한 것을 다시 권하지 않는다)."""
    core = _normalize_topic_core(option)
    return len(core) >= 4 and core in re.sub(r"[^가-힣a-zA-Z0-9]", "", body or "").lower()


def _extract_followup_options(followup_text: str, raw_options_block: str) -> list[str]:
    """<followup_options> 또는 <followup> 본문에서 최대 2개의 개별 후속 질문 버튼 문구를 추출한다."""
    opts: list[str] = []
    if raw_options_block:
        for line in raw_options_block.splitlines():
            cleaned = _format_followup_option_btn(line)
            if cleaned and len(cleaned) >= 10 and not any(vw in cleaned for vw in _VAGUE_FOLLOWUP_WORDS):
                if not _is_duplicate_topic(cleaned, opts):
                    opts.append(cleaned)
            if len(opts) >= 2:
                return opts

    if followup_text and len(opts) < 2:
        # 1차: '관련된 내용으로는 A이나 B와 같은 내용이' 패턴에서 추출
        m = re.search(
            r"관련된\s*내용으로는\s*(.+?)\s*(?:와|과)\s*같은\s*(?:내용|항목|사항|절차|정보)",
            followup_text,
        )
        target_phrase = m.group(1).strip() if m else ""
        if not target_phrase:
            m2 = re.search(
                r"혹시\s*(.+?)\s*(?:에\s*대해서도|에\s*대해|도\s*함께)\s*(?:함께\s*)?안내해",
                followup_text,
            )
            if m2:
                target_phrase = m2.group(1).strip()
        if target_phrase:
            parts = re.split(
                r"\s*(?:이나|거나|또는|및|그리고|,\s*)\s*|\s+나\s+",
                target_phrase,
            )
            for p in parts:
                p_clean = p.strip()
                if len(p_clean) < 3:
                    continue
                btn = _format_followup_option_btn(p_clean)
                if btn and not any(vw in btn for vw in _VAGUE_FOLLOWUP_WORDS):
                    if not _is_duplicate_topic(btn, opts):
                        opts.append(btn)
                if len(opts) >= 2:
                    break
    return opts[:2]


def _collect_session_seen(state: ChatState) -> tuple[list[str], list[str]]:
    """현재 세션에서 이미 다룬 FAQ ID 목록과 이미 질문/추천된 주제 목록을 수집한다."""
    seen_fids: list[str] = []
    for fid in state.get("seen_faq_ids") or []:
        if fid and fid not in seen_fids:
            seen_fids.append(fid)

    matched_id = (state.get("scenario_match") or {}).get("matched_id")
    if state.get("route") == "faq" and matched_id and matched_id not in seen_fids:
        seen_fids.append(matched_id)

    seen_qs: list[str] = []

    def _add_q(q_str: str | None) -> None:
        if not q_str:
            return
        q_c = str(q_str).strip()
        if not q_c or any(vw in q_c for vw in _VAGUE_FOLLOWUP_WORDS):
            return
        if q_c not in seen_qs:
            seen_qs.append(q_c)

    for q in state.get("seen_questions") or []:
        _add_q(q)

    for m in state.get("messages") or []:
        content = (getattr(m, "content", "") or "").strip()
        if isinstance(m, HumanMessage):
            _add_q(content)
        elif isinstance(m, AIMessage):
            for opt_m in re.finditer(
                r"<followup_options>(.*?)</followup_options>",
                content,
                flags=re.DOTALL | re.IGNORECASE,
            ):
                for line in opt_m.group(1).splitlines():
                    _add_q(_format_followup_option_btn(line))

    _add_q(state.get("user_input"))
    _add_q(state.get("standalone_question"))
    if state.get("route") == "faq":
        _add_q((state.get("scenario_match") or {}).get("matched_question"))

    return seen_fids, seen_qs


_PERSONA_PROMPT_NAMES = (
    "persona/persona",
    "persona/response_policy",
    "persona/response_examples",
)


def _render_persona_prompts(ctx: Any, route: str) -> tuple[str, list[str]]:
    """독립 페르소나 프롬프트를 합성 프롬프트 앞에 선택적으로 붙인다.

    파일이 없거나 ``PERSONA_PROMPTS_ENABLED=false``이면 빈 문자열을 반환한다.
    따라서 이 확장 파일을 수정·삭제해도 기존 composer 프롬프트와 LangGraph
    경로는 그대로 사용할 수 있다.
    """
    settings = getattr(ctx, "settings", None)
    if settings is not None and not getattr(settings, "persona_prompts_enabled", True):
        return "", []
    prompts = getattr(ctx, "prompts", None)
    if prompts is None:
        return "", []

    parts: list[str] = []
    loaded: list[str] = []
    for name in _PERSONA_PROMPT_NAMES:
        text = prompts.render_optional(name, route=route).strip()
        if text:
            parts.append(text)
            loaded.append(f"{name}.md")
    return "\n\n".join(parts), loaded

_CITE_RE = re.compile(r"\[\s*[pP]\s*(\d{1,4})\s*\]")


def _clean_citations(answer: str, evidence: list[dict]) -> tuple[str, list[int]]:
    """답변의 `[p53]` 출처 표기를 실제 근거 페이지와 대조해 정리한다 (2026-07-27 작업 9).

    모델이 근거에 없는 쪽번호를 지어내면 그 표기만 제거한다(문장은 남긴다 — 내용 자체는
    다른 근거에서 왔을 수 있다). 유효한 표기는 그대로 두고 목록을 반환해 프론트가
    근거 이미지 링크로 렌더링할 수 있게 한다.
    """
    valid = {int(e.get("page_number")) for e in (evidence or [])
             if str(e.get("page_number") or "").isdigit()}
    used: list[int] = []

    def _sub(m: re.Match) -> str:
        pg = int(m.group(1))
        if pg in valid:
            if pg not in used:
                used.append(pg)
            return f"[p{pg}]"
        return ""      # 근거에 없는 쪽번호 표기는 제거

    cleaned = _CITE_RE.sub(_sub, answer)
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r" +([.,)])", r"\1", cleaned)
    return cleaned.strip(), used


ABSTAIN_MESSAGE = (
    "죄송합니다. 현재 내부 자료로는 정확한 답변을 드리기 어렵습니다. "
    "학교 정보부 담당 선생님께 문의하시거나, 스쿨넷 서비스 지원센터(1899-0979)로 "
    "연락해 주세요."
)
# 2026-12-14(개선계획 6단계): 네트워크와 무관한 질문(급식·방송 앰프·날씨 등)에는 스쿨넷 지원센터
# 번호 대신 담당 부서 문의를 안내한다. 지원센터로 엉뚱한 문의가 가지 않게 하기 위함.
OUT_OF_SCOPE_MESSAGE = (
    "죄송합니다. 이 상담봇은 학교 네트워크(인터넷·와이파이·스쿨넷) 이용과 장애 상담만 도와드릴 수 있습니다. "
    "문의하신 내용은 학교의 해당 업무 담당 부서에 문의해 주세요."
)

# 개선계획 4-2 (2026-12-17): 근거 검증이 보류(confidence=abstain)로 끝났는데 본문이 있으면
# 단정형 요약을 앞에 두지 않는다. 화면 첫 줄(요약)에 근거 부족 안내와 확인할 원문 페이지를 보이고,
# 원래 요약·본문은 '자세한 설명'(접힌 영역)으로 내린다. 노란 경고(warnings)는 화면에 안 뜨므로 본문에 넣는다.
ABSTAIN_BODY_NOTICE = (
    "자료에서 질문에 꼭 맞는 근거를 찾지 못해 확답드리기 어렵습니다. "
    "아래는 관련 자료에 나온 내용이니 원문을 직접 확인해 주세요."
)
_SUMMARY_RE = re.compile(r"<summary>(.*?)</summary>", re.DOTALL | re.IGNORECASE)
_DETAILS_RE = re.compile(r"<details>(.*?)</details>", re.DOTALL | re.IGNORECASE)
_DOC_NAME_LEAD_RE = re.compile(r"^(?:[★☆※\s.]+|\(첨부\)_?)+")


def _source_pages_line(evidence: list[dict] | None, *, max_docs: int = 2, max_pages: int = 3) -> str:
    """근거 순서대로 '확인할 원문: 「문서」 21·11·9쪽' 한 줄. 근거가 없으면 빈 문자열."""
    order: list[str] = []
    pages: dict[str, list[int]] = {}
    for ev in evidence or []:
        name = str(ev.get("document_name") or "").strip()
        num = ev.get("page_number")
        if not name or num in (None, ""):
            continue
        try:
            num = int(num)
        except (TypeError, ValueError):
            continue
        if name not in pages:
            if len(order) >= max_docs:
                continue
            order.append(name)
            pages[name] = []
        if num not in pages[name] and len(pages[name]) < max_pages:
            pages[name].append(num)
    parts = []
    for name in order:
        stem = name.rsplit(".", 1)[0] if "." in name else name
        stem = _DOC_NAME_LEAD_RE.sub("", stem).replace("_", " ").strip() or stem
        parts.append(f"「{stem}」 " + "·".join(str(n) for n in pages[name]) + "쪽")
    return ("확인할 원문: " + ", ".join(parts)) if parts else ""


def hedge_abstain_answer(answer: str, evidence: list[dict] | None) -> str:
    """보류 판정 답변을 단정형으로 보이지 않게 바꾼다(요약 자리에 안내·원문 페이지)."""
    text = str(answer or "")
    if not text.strip() or ABSTAIN_BODY_NOTICE in text:
        return text
    head = ABSTAIN_BODY_NOTICE
    line = _source_pages_line(evidence)
    if line:
        head += "\n" + line
    sm, dm = _SUMMARY_RE.search(text), _DETAILS_RE.search(text)
    if sm and dm and sm.start() < dm.start():
        old_summary, old_details = sm.group(1).strip(), dm.group(1).strip()
        moved = "\n\n".join(x for x in ("관련 자료 내용:\n" + old_summary if old_summary else "", old_details) if x)
        return (text[:sm.start()] + f"<summary>\n{head}\n</summary>" + text[sm.end():dm.start()]
                + f"<details>\n{moved}\n</details>" + text[dm.end():])
    return f"{head}\n\n{text.strip()}"


class EmptyInputError(Exception):
    """빈 자유 입력."""


def _node_meta(meta: dict, tags: list | None = None) -> None:
    """현재 노드 run 에 판단 근거 metadata(+tags)를 붙인다(추적 켜져 있을 때만)."""
    try:
        from ..observability.langsmith import add_node_metadata

        add_node_metadata(meta, tags=tags)
    except Exception:
        pass


def _trace(state: ChatState, node: str, detail: str) -> list:
    rows = list(state.get("trace") or [])
    rows.append({"node": node, "detail": detail})
    return rows


def _writer():
    """현재 노드의 custom stream writer(없으면 None). 스트리밍 중이 아니면 no-op."""
    try:
        from langgraph.config import get_stream_writer

        return get_stream_writer()
    except Exception:  # noqa: BLE001 - 스트리밍 컨텍스트 밖
        return None


def _progress(stage: str, msg: str) -> None:
    """SSE 진행상황 1건 발신(스트리밍이 아니면 조용히 무시)."""
    w = _writer()
    if w is None:
        return
    try:
        w({"stage": stage, "msg": msg})
    except Exception:  # noqa: BLE001
        pass


def make_nodes(ctx: Any) -> dict[str, Callable[[ChatState], dict]]:
    tree = ctx.tree
    faq = ctx.faq
    matcher = ctx.matcher
    settings = ctx.settings

    def _get_tree():
        return getattr(ctx, "tree", None) or tree

    def _get_faq():
        return getattr(ctx, "faq", None) or faq

    def _get_matcher():
        return getattr(ctx, "matcher", None) or matcher

    from ..rag.adapter_util import make_evidence_copier

    _evidence_copier = make_evidence_copier(settings.evidence_root)

    # SpokenRobustnessEngine 지연/조건부 초기화
    spoken_engine = None
    if settings.robustness_tool_enabled:
        from ..robustness_tool import SpokenRobustnessEngine
        backend_wrapper = (lambda prompt: ctx.llm.chat(prompt)) if getattr(ctx, "llm", None) else None
        spoken_engine = SpokenRobustnessEngine(backend=backend_wrapper, config=settings)

    def _faq_run_id(faq_id: str) -> str:
        """faq_id('스쿨넷:2')는 URL 안전하지 않으므로 결정론적 해시 폴더명으로."""
        import hashlib

        return "faq" + hashlib.md5(faq_id.encode("utf-8")).hexdigest()[:12]

    def _faq_source_docs(faq_id: str) -> list[dict]:
        """FAQ 근거 문서 목록(코퍼스에서 식별된 것). 쪽번호 미인용이면 pages 는 빈 리스트.

        실측: FAQ 236행 중 199행이 쪽번호 없이 문서명만 인용한다 → 이미지는 못 붙여도
        '어떤 문서를 근거로 한 답변인지'는 보여줄 수 있다.
        """
        rows = (ctx.faq_links or {}).get(faq_id) or []
        return [
            {"document_name": r.get("document_name"),
             "pages": [p.get("page") for p in (r.get("pages") or [])]}
            for r in rows
        ]

    def _faq_evidence(faq_id: str, max_images: int = 3) -> list[dict]:
        """faq_doc_links 로 근거 페이지 이미지를 복사해 URL 목록 반환(LLM 0회, 파일 복사만).

        빌드 시점에 저장한 image_rel(파싱캐시 기준 상대경로)만 쓰므로 ragcore 로딩이 필요 없다.
        """
        rows = (ctx.faq_links or {}).get(faq_id) or []
        if not rows:
            return []
        run_id = _faq_run_id(faq_id)
        out: list[dict] = []
        rank = 1
        for row in rows:
            for pg in row.get("pages") or []:
                if rank > max_images:
                    return out
                rel = pg.get("image_rel")
                if not rel:
                    continue
                src = settings.parsed_dir / rel
                if not src.is_file():
                    continue
                urls = _evidence_copier(
                    {"_run_id": run_id, "page_number": pg.get("page"),
                     "page_image_resolved": str(src)},
                    rank,
                )
                if urls.get("image_url"):
                    out.append({
                        "rank": rank,
                        "document_name": row.get("document_name"),
                        "page_number": pg.get("page"),
                        "image_url": urls["image_url"],
                        "table_url": None,
                    })
                    rank += 1
        return out

    def _unsupported_claims(answer: str, context: str) -> list[str]:
        """합성문이 근거에 없는 숫자/코드를 새로 만들어냈는지(LLM 0회 결정론 대조).

        rag3.verify.check_claims_supported 재사용. 임포트 실패 시 검사 생략([]).
        """
        try:
            from ..rag.adapter_util import prepare_ragcore_imports

            prepare_ragcore_imports(settings)
            from rag3.verify import check_claims_supported

            return check_claims_supported(answer or "", context or "")
        except Exception:  # noqa: BLE001
            return []

    # ---------- 1. normalize_input ----------
    def normalize_input(state: ChatState) -> dict:
        out = new_turn_defaults()
        out["_turn_started_at"] = time.time()
        input_type = state.get("input_type") or "text"

        if input_type == "action":
            if state.get("action_type") != "scenario_option":
                raise InvalidActionError("지원하지 않는 action.type")
            if not state.get("action_node_id") or not state.get("selected_option_id"):
                raise InvalidActionError("action 에 node_id/option_id 누락")
            out["normalized_question"] = None
            act_label = (state.get("action_label") or "").strip()
            if act_label:
                out["messages"] = [HumanMessage(content=f"[선택] {act_label}")]
            out["trace"] = _trace(
                {"trace": out["trace"]},
                "normalize_input",
                f"버튼 입력(node={state.get('action_node_id')}, "
                f"option={state.get('selected_option_id')})",
            )
        else:
            raw = (state.get("user_input") or "").strip()
            if not raw:
                raise EmptyInputError("빈 질문")

            # '네, [구체적 주제]에 대해 알려주세요' 형태의 명시적 후속 질문 버튼 클릭인 경우
            # 대화 메모리(messages)에는 원본(raw)을 남기되, 검색용 쿼리에서는 앞의 '네, '를 제거해 검색 정밀도를 높인다.
            explicit_followup_q = _extract_explicit_followup_query(raw)
            search_raw = explicit_followup_q if explicit_followup_q else raw

            # 먼저 질문(search_raw)이 FAQ와 정확히 일치(Exact Match)하는지 확인
            norm_raw = normalize_text(search_raw)
            curr_faq = _get_faq()
            exact_entry = curr_faq.exact(norm_raw) if curr_faq else None

            if exact_entry is not None:
                # 정확히 일치하는 FAQ가 있으면 강건성 툴을 거치지 않고 우회하여 바로 매칭
                out["user_input"] = search_raw
                out["normalized_question"] = norm_raw
                out["messages"] = [HumanMessage(content=raw)]
                out["trace"] = _trace(
                    {"trace": out["trace"]},
                    "normalize_input",
                    f"자유 입력 정규화(len={len(raw)}) | FAQ 정확 일치 우회",
                )
            elif spoken_engine is not None:
                # 구어체 및 오타 강건성 툴 적용
                _progress("robustness", "구어체 및 오타 자동 교정 중...")
                robust_res = spoken_engine.run(search_raw)
                final_query = robust_res["final_query"]

                out["user_input"] = final_query
                out["normalized_question"] = normalize_text(final_query)
                # 대화 메모리: 사용자 발화는 원본(raw) 보존하여 UI에 출력
                out["messages"] = [HumanMessage(content=raw)]

                detail_msg = f"자유 입력 정규화(len={len(raw)})"
                if robust_res["is_colloquial"] or robust_res["preprocessed_query"] != search_raw:
                    detail_msg += f" | 강건성 툴 적용: {raw} -> {final_query}"

                out["trace"] = _trace(
                    {"trace": out["trace"]},
                    "normalize_input",
                    detail_msg,
                )

                # LangSmith 트레이스용 메타데이터 기록
                _node_meta(
                    {
                        "original_query": raw,
                        "final_query": final_query,
                        "is_colloquial": robust_res["is_colloquial"],
                        "preprocessed_query": robust_res["preprocessed_query"],
                        "llm_query_rewritten": robust_res["llm_query_rewritten"],
                        "llm_query_rewrite_applied": robust_res["llm_query_rewrite_applied"],
                    },
                    tags=["robustness_tool"],
                )
            else:
                out["user_input"] = search_raw
                out["normalized_question"] = normalize_text(search_raw)
                # 대화 메모리: 사용자 발화를 이력에 추가(add_messages 리듀서가 누적).
                out["messages"] = [HumanMessage(content=raw)]
                out["trace"] = _trace(
                    {"trace": out["trace"]},
                    "normalize_input",
                    f"자유 입력 정규화(len={len(raw)})",
                )
        return out

    # ---------- 2. load_or_update_session ----------
    def load_or_update_session(state: ChatState) -> dict:
        out: dict = {}
        if state.get("input_type") == "text":
            # 자유 입력: 이전 시나리오 위치가 라우팅에 영향 주지 않도록 중단하되,
            # 직전 시나리오 이동 경로는 last_scenario_path 에 보존해 후속 질문 맥락화에 활용한다.
            prev_path = list(state.get("scenario_path") or [])
            out.update(
                scenario_id=None,
                current_node_id=None,
                scenario_completed=False,
                scenario_path=[],
            )
            if prev_path:
                out["last_scenario_path"] = prev_path
            detail = "자유 입력 → 시나리오 상태 중단(직전 경로 맥락 보존)"
        else:
            if state.get("scenario_path") is None:
                out["scenario_path"] = []
            detail = "버튼 입력 → 시나리오 상태 유지"
        out["trace"] = _trace(state, "load_or_update_session", detail)
        return out

    # ---------- 3. scenario_action_handler ----------
    def scenario_action_handler(state: ChatState) -> dict:
        curr_tree = _get_tree()
        node_id = state.get("action_node_id")
        option_id = state.get("selected_option_id")
        label = state.get("action_label") or ""
        next_node = curr_tree.resolve_option(node_id, option_id)

        path = list(state.get("scenario_path") or [])
        if option_id == "__restart__" or next_node.node_id == curr_tree.root_node_id:
            path = []
            scenario_completed = False
        else:
            if label:
                path.append(label)
            scenario_completed = next_node.is_terminal

        _node_meta(
            {
                "from_node": node_id,
                "option_id": option_id,
                "to_node": next_node.node_id,
                "to_type": next_node.node_type,
                "terminal": next_node.is_terminal,
            },
            tags=["scenario_nav"],
        )
        out = {
            "scenario_id": next_node.scenario_id,
            "current_node_id": next_node.node_id,
            "scenario_path": path,
            "scenario_completed": scenario_completed,
            "trace": _trace(
                state,
                "scenario_action_handler",
                f"이동 → {next_node.node_id}({next_node.node_type})",
            ),
        }
        return out

    # ---------- 3.5 contextualize_query (Phase 3, 후속질문 재작성 + 감독관 되묻기 연동) ----------
    def contextualize_query(state: ChatState) -> dict:
        """자유입력 & 후속질문일 때만 대화 이력으로 자립형 질문 재작성.

        게이트: settings.contextualize_enabled ∧ text ∧ (이전 사용자 발화 ≥1 또는 직전 시나리오/되묻기 존재).
        그 외에는 pass-through(standalone_question=원문). LLM 실패 시에도 원문 유지.
        """
        if state.get("input_type") != "text":
            return {}
        user_q = (state.get("user_input") or "").strip()
        msgs = state.get("messages") or []
        humans = [m for m in msgs if isinstance(m, HumanMessage)]
        pending_cands = list(state.get("pending_clarify_candidates") or [])
        last_scen_path = list(state.get("last_scenario_path") or [])

        # [감독관 되묻기 직후 자유입력 번호 선택("1번이요", "두 번째 거") 0초 즉시 해소]
        if pending_cands:
            picked = _match_ordinal_clarify_reply(user_q, pending_cands)
            curr_faq = _get_faq()
            if picked and curr_faq and curr_faq.get(picked.get("faq_id")) is not None:
                entry = curr_faq.get(picked.get("faq_id"))
                new_match = {
                    "decision": "accept",
                    "decision_reason": "clarify 되묻기 후 사용자 텍스트 번호 선택",
                    "best_score": 1.0,
                    "matched_id": entry.id,
                    "matched_question": entry.question,
                    "matched_sheet": entry.sheet,
                    "matched_row": entry.row,
                }
                _node_meta(
                    {"rewritten": True, "clarify_text_pick": entry.id, "standalone_question": entry.question},
                    tags=["contextualized", "clarify_resolved:text_ordinal"],
                )
                return {
                    "standalone_question": entry.question,
                    "normalized_question": normalize_text(entry.question),
                    "contextualized": True,
                    "scenario_match": new_match,
                    "scenario_match_score": 1.0,
                    "scenario_match_margin": 1.0,
                    "pending_clarify_candidates": [],
                    "trace": _trace(
                        state, "contextualize_query",
                        f"되묻기 텍스트 번호 선택({user_q}) → {entry.id} 즉시 매칭",
                    ),
                }

        # 없는 번호("2번이요"인데 후보 1개) → 재작성·검색 없이 route_decider 에서 후보를 다시 보여 준다.
        # '아니요'만 답한 경우 → 원래 질문으로 되돌려 매뉴얼 검색(연속 되묻기 방지 규칙)으로 보낸다.
        # 두 경우 모두 이후 검색에 쓸 질문은 번호/부정 응답이 아니라 되묻기를 부른 원래 질문이다.
        if pending_cands:
            missing = _is_missing_ordinal(user_q, pending_cands)
            if missing or _CLARIFY_NO_RE.match(_clarify_reply_text(user_q)):
                origin = (state.get("pending_clarify_question") or "").strip()
                if missing or origin:
                    base_q = origin or user_q
                    return {
                        "standalone_question": base_q,
                        "normalized_question": normalize_text(base_q),
                        "contextualized": bool(origin),
                        "trace": _trace(
                            state, "contextualize_query",
                            "없는 번호 선택 → 후보 재안내" if missing else "되묻기 부정 응답 → 원래 질문으로 검색",
                        ),
                    }

        has_prior_context = len(humans) >= 2 or bool(pending_cands) or bool(last_scen_path)
        if not settings.contextualize_enabled or not has_prior_context:
            return {"standalone_question": user_q, "contextualized": False}

        # [명시적 후속 질문 버튼 클릭('네, [구체적 주제]에 대해 알려주세요') 보호]
        # 사용자가 분리된 후속 버튼(1번 또는 2번 주제)을 클릭한 경우, 이미 질문 자체에 구체적 주제가 명시되어 있으므로
        # contextualize LLM이 이전 턴의 첫 번째 주제로 잘못 덮어쓰지 않도록 원문(user_q) 그대로 독립 검색한다.
        last_human_raw = (getattr(humans[-1], "content", "") or "").strip() if humans else ""
        if _extract_explicit_followup_query(last_human_raw) is not None:
            _node_meta(
                {"rewritten": False, "explicit_followup_button": True, "standalone_question": user_q},
                tags=["contextualize:bypass:explicit_followup_btn"],
            )
            return {
                "standalone_question": user_q,
                "normalized_question": state.get("normalized_question") or normalize_text(user_q),
                "contextualized": False,
                "trace": _trace(
                    state, "contextualize_query",
                    f"명시적 후속 질문 버튼 클릭 → 독립 주제 그대로 검색({user_q[:40]})",
                ),
            }

        # [최적화] 사용자의 현재 질문 원문 자체가 이미 FAQ/시나리오에 명확히 매칭(exact/accept)되는 경우,
        # 대화 맥락 재작성(LLM)을 건너뛰고 원문 그대로 즉시 매칭으로 직행한다.
        norm_q = state.get("normalized_question") or normalize_text(user_q)
        try:
            matcher = _get_matcher()
            mr_pre = matcher.match(norm_q)
            if mr_pre.accepted:
                _node_meta(
                    {"pre_matched": True, "decision": mr_pre.decision, "matched_id": mr_pre.matched_id},
                    tags=["contextualize:bypass:faq_matched"],
                )
                return {
                    "standalone_question": user_q,
                    "normalized_question": norm_q,
                    "contextualized": False,
                    "scenario_match": mr_pre.to_dict(),
                    "scenario_match_score": mr_pre.best_score,
                    "scenario_match_margin": mr_pre.margin_observed,
                    "trace": _trace(state, "contextualize_query", f"원문 FAQ 매칭 성공({mr_pre.decision}) → 대화 맥락 재작성 생략"),
                }
        except Exception:
            pass

        _progress("contextualize", "이전 대화를 참고해 질문을 정리하고 있어요…")
        history = _format_history(msgs[:-1], limit_chars=2000)
        if last_scen_path:
            scen_prefix = f"[직전 시나리오 상담 경로: {' > '.join(last_scen_path)}]"
            history = f"{scen_prefix}\n{history}".strip()
        rewritten = user_q
        if ctx.llm is not None and ctx.prompts is not None:
            prompt = ctx.prompts.render("contextualize", history=history, question=user_q)
            out = ctx.llm.chat(prompt)
            if out:
                # 모델이 설명을 덧붙이는 경우 방어 — 첫 줄만 사용
                rewritten = out.splitlines()[0].strip().strip('"').strip() or user_q
        if rewritten and rewritten != user_q:
            _node_meta({"rewritten": True, "standalone_question": rewritten}, tags=["contextualized"])
            return {
                "standalone_question": rewritten,
                "normalized_question": normalize_text(rewritten),
                "contextualized": True,
                "trace": _trace(state, "contextualize_query", f"후속질문 재작성 → {rewritten[:40]}"),
            }
        return {
            "standalone_question": user_q,
            "contextualized": False,
            "trace": _trace(state, "contextualize_query", "재작성 불필요(원문 유지)"),
        }

    # ---------- 4. scenario_matcher ----------
    def scenario_matcher(state: ChatState) -> dict:
        # contextualize_query 단계에서 이미 pre_matched 된 결과가 있다면 재계산 없이 즉시 사용
        existing_match = state.get("scenario_match")
        if existing_match and existing_match.get("decision") in ("exact", "accept"):
            _node_meta(
                {
                    "match_decision": existing_match["decision"],
                    "best_score": round(existing_match.get("best_score", 0.0), 4),
                    "threshold": existing_match.get("threshold", 0.0),
                    "matched_id": existing_match.get("matched_id"),
                    "pre_matched": True,
                },
                tags=[f"match:{existing_match['decision']}"],
            )
            return {
                "trace": _trace(state, "scenario_matcher", f"사전 매칭 결과 재사용({existing_match['decision']})"),
            }

        if _is_missing_ordinal(state.get("user_input") or "", list(state.get("pending_clarify_candidates") or [])):
            return {"trace": _trace(state, "scenario_matcher", "없는 번호 선택 → 매칭 생략")}

        norm = state.get("normalized_question") or ""
        mr = _get_matcher().match(norm)
        _node_meta(
            {
                "match_decision": mr.decision,
                "best_score": round(mr.best_score, 4),
                "second_score": round(mr.second_score, 4),
                "margin_observed": round(mr.margin_observed, 4),
                "threshold": mr.threshold,
                "matched_id": mr.matched_id,
                "matched_question": mr.matched_question,
            },
            tags=[f"match:{mr.decision}"],
        )
        return {
            "scenario_match": mr.to_dict(),
            "scenario_match_score": mr.best_score,
            "scenario_match_margin": mr.margin_observed,
            "trace": _trace(
                state,
                "scenario_matcher",
                f"decision={mr.decision}, best={mr.best_score:.3f}, "
                f"margin={mr.margin_observed:.3f}",
            ),
        }

    # ---------- 5. route_decider ----------
    def route_decider(state: ChatState) -> dict:
        prev_cands = list(state.get("pending_clarify_candidates") or [])
        was_pending_clarify = bool(prev_cands)
        if state.get("input_type") == "text" and _is_missing_ordinal(state.get("user_input") or "", prev_cands):
            reason = f"없는 번호 선택(후보 {len(prev_cands)}개) → 후보 재안내"
            msg = _build_clarify_reprompt_message(prev_cands)
            _node_meta({"route": "clarify", "route_reason": reason}, tags=["route:clarify"])
            return {
                "route": "clarify",
                "route_reason": reason,
                "clarify_candidates": prev_cands,
                "clarify_message": msg,
                "pending_clarify_candidates": prev_cands,
                "messages": [AIMessage(content=msg)],
                "trace": _trace(state, "route_decider", f"route=clarify ({reason})"),
            }
        route, reason = decide_route(
            state,
            clarify_enabled=settings.clarify_enabled,
            clarify_min_score=settings.clarify_min_score,
        )
        # 직전 턴에 이미 되묻기(clarify)를 수행했고 사용자가 텍스트로 후속 답변을 입력한 경우,
        # 연속 되묻기 루프에 빠지지 않도록 RAG 상세 검색으로 바로 진입시킨다.
        if route == "clarify" and was_pending_clarify:
            route = "rag3x"
            reason = "되묻기 직후 후속 질문 → 연속 되묻기 방지 및 RAG 직행"

        match = dict(state.get("scenario_match") or {})
        override_match: dict | None = None

        # 챗봇이 제시한 후속 버튼('네, …에 대해 알려주세요')을 누른 턴은 주제가 이미 구체적이므로 되묻지 않는다.
        # user_input 은 정규화 과정에서 '네,' 가 빠질 수 있으므로 마지막 사용자 메시지 원문으로 판별한다.
        humans = [m for m in (state.get("messages") or []) if isinstance(m, HumanMessage)]
        last_human_raw = (getattr(humans[-1], "content", "") or "").strip() if humans else ""
        is_followup_click = _extract_explicit_followup_query(
            last_human_raw or state.get("user_input") or "") is not None
        if route == "clarify" and is_followup_click:
            route, reason, override_match = _resolve_without_clarify(
                match, settings, "후속 버튼 클릭 문장 → 되묻기 생략")
        elif (route == "rag3x" and not settings.clarify_enabled and not was_pending_clarify
              and match.get("decision") == "reject_ambiguous"):
            # 되묻기를 꺼도 1위가 확실하면 FAQ 로 답한다(후속 버튼 클릭 또는 2위가 하한 미만). 나머지는 RAG.
            if is_followup_click:
                route, reason, override_match = _resolve_without_clarify(
                    match, settings, "후속 버튼 클릭 문장(되묻기 OFF)")
            else:
                top2 = _clarify_candidates(_get_matcher(), state.get("normalized_question") or "",
                                           match, settings)[:2]
                curr_faq = _get_faq()
                umbrella = curr_faq is not None and any(
                    getattr(curr_faq.get(c.get("faq_id")), "followup_ids", None) for c in top2)
                if len(top2) == 1:
                    route, reason, override_match = _resolve_without_clarify(
                        match, settings, "2위 후보가 하한 미만(되묻기 OFF)")
                elif umbrella:
                    # 2026-12-10: '로그인이 안 돼요' 같은 포괄 FAQ(고정 후속 버튼이 있는 FAQ)는 구체적인 FAQ 와
                    # 경합해도 애매한 것이 아니다. 1위로 답한다(포괄이 1위면 시스템별 버튼이 함께 나간다).
                    route, reason, override_match = _resolve_without_clarify(
                        match, settings, "포괄 FAQ 와 경합 → 1위 FAQ 채택(되묻기 OFF)")

        candidates: list[dict] = []
        if route == "clarify":
            norm = state.get("normalized_question") or ""
            candidates = _clarify_candidates(_get_matcher(), norm, match, settings)
            # 관련 후보가 하나도 없으면 RAG, 1위만 남았고 1위가 자동채택 임계 이상이면 그 FAQ 로 답한다.
            if not candidates:
                route, reason = "rag3x", "되묻기 후보가 모두 하한 미만 → RAG"
            elif len(candidates) == 1 and match.get("decision") == "reject_ambiguous":
                route, reason, override_match = _resolve_without_clarify(
                    match, settings, "되묻기 2위 후보가 하한 미만 → 1위 FAQ 채택")

        _node_meta({"route": route, "route_reason": reason}, tags=[f"route:{route}"])

        if override_match is not None:
            return {
                "route": route,
                "route_reason": reason,
                "scenario_match": override_match,
                "pending_clarify_candidates": [],
                "trace": _trace(state, "route_decider", f"route={route} ({reason})"),
            }

        if route == "clarify":
            user_q = (state.get("standalone_question") or state.get("user_input") or "").strip()
            lead = None

            # 선택지는 코드가 후보 원문으로 만든다. 후보가 1개면 LLM 을 부르지 않는다.
            if ctx.llm is not None and ctx.prompts is not None and len(candidates) >= 2:
                _progress("clarify", "정확한 안내를 위해 질문 의도를 확인하고 있어요…")
                history_text = _format_history((state.get("messages") or [])[:-1], limit_chars=800) or "(첫 질문)"
                prompt = ctx.prompts.render_optional(
                    "supervisor_clarify",
                    question=user_q,
                    history=history_text,
                )
                if prompt:
                    model_to_use = (
                        settings.faq_composer_model
                        if getattr(settings, "rag_backend", "gemini") == "ollama"
                        else None
                    )
                    try:
                        raw_out = ctx.llm.chat(prompt, model=model_to_use) if model_to_use else ctx.llm.chat(prompt)
                    except TypeError:
                        raw_out = ctx.llm.chat(prompt)
                    lead = _clean_clarify_lead(raw_out)

            clarify_msg = _build_clarify_message(candidates, lead)

            return {
                "route": route,
                "route_reason": reason,
                "clarify_candidates": candidates,
                "clarify_message": clarify_msg,
                "pending_clarify_candidates": candidates,
                "pending_clarify_question": user_q,
                "messages": [AIMessage(content=clarify_msg)],
                "trace": _trace(state, "route_decider", f"route={route} ({reason}) | 감독관 되묻기 생성"),
            }

        return {
            "route": route,
            "route_reason": reason,
            "clarify_bypassed": "되묻기 대신 문서 검색" in reason,
            "pending_clarify_candidates": [],
            "trace": _trace(state, "route_decider", f"route={route} ({reason})"),
        }

    # ---------- 5.5 clarify_node (Phase 3, HITL 인터럽트) ----------
    def clarify_node(state: ChatState) -> Command:
        """애매 매칭 시 감독관 되묻기 메시지와 상위 후보를 제시하고 실행을 일시정지(interrupt).

        재개(Command(resume={"choice": faq_id | "__none__"})) 시:
          - 후보 선택 → scenario_match 를 해당 FAQ accept 로 덮어쓰고 route="faq" → scenario_answer.
          - "__none__" → route="rag3x" → rag3x_answer.
        interrupt() 이전 코드는 재개 시 재실행되므로 부작용을 두지 않는다(상태 조회만).
        """
        norm = state.get("normalized_question") or ""
        curr_matcher = _get_matcher()
        curr_faq = _get_faq()
        candidates = state.get("clarify_candidates")
        if not candidates and curr_matcher:
            candidates = _clarify_candidates(curr_matcher, norm, state.get("scenario_match") or {}, settings)
        candidates = candidates or []
        clarify_msg = state.get("clarify_message") or _build_clarify_message(candidates)

        # 여기서 일시정지. resume 값이 choice 로 반환된다.
        resume = interrupt({
            "type": "clarify",
            "message": clarify_msg,
            "candidates": candidates,
        })
        choice = (resume or {}).get("choice") if isinstance(resume, dict) else resume

        if choice and choice != "__none__" and curr_faq and curr_faq.get(choice) is not None:
            entry = curr_faq.get(choice)
            new_match = {
                "decision": "accept",
                "decision_reason": "clarify 되묻기에서 사용자가 후보 선택",
                "best_score": 1.0,
                "matched_id": entry.id,
                "matched_question": entry.question,
                "matched_sheet": entry.sheet,
                "matched_row": entry.row,
            }
            _node_meta({"clarify_choice": choice}, tags=["clarify_resolved:faq"])
            return Command(
                goto="scenario_answer",
                update={
                    "route": "faq",
                    "route_reason": "clarify 후 사용자 후보 선택",
                    "clarify_choice": choice,
                    "pending_clarify_candidates": [],
                    "scenario_match": new_match,
                    "trace": _trace(state, "clarify_node", f"후보 선택 → {entry.id}"),
                },
            )
        _node_meta({"clarify_choice": "__none__"}, tags=["clarify_resolved:rag"])
        return Command(
            goto="rag3x_answer",
            update={
                "route": "rag3x",
                "route_reason": "clarify 후 '해당없음' → RAG",
                "clarify_choice": "__none__",
                "pending_clarify_candidates": [],
                "trace": _trace(state, "clarify_node", "해당없음 → RAG"),
            },
        )

    # ---------- 6. scenario_answer ----------
    def scenario_answer(state: ChatState) -> dict:
        curr_tree = _get_tree()
        curr_faq = _get_faq()
        if state.get("input_type") == "action":
            node = curr_tree.get_node(state.get("current_node_id"))
            if node.is_terminal:
                out = {
                    "final_answer": node.answer_text,
                    "answer_path": "scenario",
                    "answer_source": "scenario_tree",
                    "confidence": "n/a",
                    "options": curr_tree.options_payload(node),
                    "scenario_completed": True,
                    "source_meta": {
                        "type": "scenario",
                        "scenario_id": node.scenario_id,
                        "node_id": node.node_id,
                        "answer_source": node.answer_source,
                        "ref_sheet": node.answer_ref_sheet,
                        "ref_row": node.answer_ref_row,
                    },
                }
            else:
                out = {
                    "final_answer": node.text,
                    "answer_path": "scenario",
                    "answer_source": "scenario_tree",
                    "confidence": "n/a",
                    "options": curr_tree.options_payload(node),
                    "scenario_completed": False,
                    "source_meta": {
                        "type": "scenario",
                        "scenario_id": node.scenario_id,
                        "node_id": node.node_id,
                    },
                }
            out["trace"] = _trace(
                state, "scenario_answer", f"시나리오 노드 {node.node_id} 응답"
            )
            return out

        # 자유 입력 + FAQ 유사도 통과 → 저장된 모범 답변 그대로(LLM 미사용)
        match = state.get("scenario_match") or {}
        entry = curr_faq.get(match.get("matched_id")) if (curr_faq and match.get("matched_id")) else None
        if entry is None:
            return {
                "final_answer": None,
                "answer_path": "none",
                "answer_source": "none",
                "confidence": "unknown",
                "trace": _trace(state, "scenario_answer", "FAQ 매칭 항목 없음(이상)"),
            }
        return {
            "final_answer": entry.answer,  # 원문 그대로(합성은 compose_answer 가 별도 필드로)
            "answer_path": "scenario",
            "answer_source": "faq_match",
            "confidence": "n/a",
            "options": [],
            "original_answer": entry.answer,
            "faq_evidence": _faq_evidence(entry.id),
            "source_meta": {
                "type": "faq",
                "sheet": entry.sheet,
                "row": entry.row,
                "no": entry.no,
                "question_type": entry.question_type,
                "fault_type": entry.fault_type,
                "source_files": entry.source_files,
                "evidence_docs": _faq_source_docs(entry.id),   # 코퍼스에서 식별된 근거 문서
                "matched_question": entry.question,
                "best_score": match.get("best_score"),
            },
            "trace": _trace(
                state, "scenario_answer",
                f"FAQ 모범답변 반환({entry.id}, score={match.get('best_score')})",
            ),
        }

    # ---------- 7. rag3x_answer (Phase 1: blackbox 어댑터) ----------
    def rag3x_answer(state: ChatState) -> dict:
        question = (state.get("standalone_question") or state.get("user_input") or "").strip()
        t0 = time.time()
        from ..observability.langsmith import traced_call

        _progress("rag", "내부 자료를 검색하고 있어요…")
        # RAG 서브그래프는 별도 Pregel 루프라 stream writer 가 전파되지 않는다.
        # 부모 노드에서 writer 를 잡아 콜백으로 넘겨 내부 단계도 스트리밍한다.
        writer = _writer()

        def _emit(ev: dict) -> None:
            if writer is not None:
                try:
                    writer(ev)
                except Exception:  # noqa: BLE001
                    pass

        def _do_ask(*, q):
            try:
                return ctx.rag_adapter.ask(q, progress=_emit)
            except TypeError:
                # progress 를 받지 않는 어댑터(구버전/테스트용)와의 호환
                return ctx.rag_adapter.ask(q)

        result = traced_call("rag3x.ask", _do_ask, run_type="tool", q=question)
        elapsed = time.time() - t0
        timings = dict(state.get("timings") or {})
        timings["rag_s"] = elapsed

        m = result.get("metrics") or {}
        ts = m.get("timings_seconds") or {}
        # 4-4: RAG 내부 단계별 소요 시간(검색·근거 판별·생성·검증·재생성 등)을 응답 timings 에 평평하게 싣는다.
        for step, sec in ts.items():
            if step != "total" and isinstance(sec, (int, float)):
                timings[f"rag_{step}_s"] = float(sec)
        _node_meta(
            {
                "confidence": result.get("confidence"),
                "answer_path": result.get("answer_path"),
                "rerank_top_score": result.get("rerank_top_score"),
                "rag_route_reason": result.get("route_reason"),
                "evidence_count": len(result.get("evidence") or []),
                "retrieve_s": ts.get("retrieve"),
                "answer_s": ts.get("answer"),
                "total_model_calls": m.get("total_model_calls"),
                "run_id": result.get("run_id"),
            },
            tags=[f"rag_conf:{result.get('confidence')}", f"rag_path:{result.get('answer_path')}"],
        )
        return {
            "rag_result": result,
            "_rag_run_id": result.get("run_id"),
            "timings": timings,
            "trace": _trace(
                state, "rag3x_answer",
                f"RAG 응답(run={result.get('run_id')}, "
                f"conf={result.get('confidence')}, path={result.get('answer_path')})",
            ),
        }

    # ---------- 8. rag_result_evaluator ----------
    def rag_result_evaluator(state: ChatState) -> dict:
        cur_settings = getattr(ctx, "settings", settings)
        route, reason, warns = evaluate_rag_result(
            state,
            web_enabled=getattr(cur_settings, "web_search_enabled", False),
            web_scope=getattr(cur_settings, "web_search_scope", "in_domain_unresolved"),
        )
        warnings = list(state.get("warnings") or []) + warns
        _node_meta({"eval_route": route, "eval_reason": reason}, tags=[f"eval:{route}"])
        return {
            "route": route,
            "route_reason": reason,
            "warnings": warnings,
            "trace": _trace(state, "rag_result_evaluator", f"route={route} ({reason})"),
        }

    # ---------- 9. web_search_answer ----------
    def _domain_gate(question: str) -> bool | None:
        """이 질문이 상담봇 담당 범위인지 소형 LLM 1회로 판정(True/False/None=판정불가)."""
        if ctx.llm is None or ctx.prompts is None:
            return None
        raw = ctx.llm.chat(ctx.prompts.render("web_domain_gate", question=question))
        return parse_domain_verdict(raw)

    def web_search_answer(state: ChatState) -> dict:
        """마지막 보루 — 내부 자료로 못 답한 질문을 웹검색(Gemini Grounding)으로 보완.

        두 곳에서 들어온다.
          ① rag_result_evaluator — RAG 가 **답변 자체를 못 만든 경우**(빈 답/path=none)
          ② answer_grader — 답변은 나왔지만 **질문을 해결하지 못한 경우**(UNRESOLVED).
             "제공된 자료에서 확인할 수 없습니다" 류가 여기다. 실사용에서 훨씬 흔한 반려 형태라,
             ①만으로는 웹검색이 사실상 발동하지 않았다(2026-08-03 실측).

        **범위 안 질문에만** 호출한다. 웹검색은 유료(검색 1회당 과금)이고 잡담·타분야 질문까지
        웹에서 답하면 상담봇의 역할 경계가 무너지기 때문이다. 그래서 provider 호출 전에
        도메인 게이트(LLM 1회)를 둔다. WEB_SEARCH_SCOPE=any_unresolved 면 게이트를 건너뛴다.

        게이트가 막거나 웹검색이 빈손이면 **직전 답변으로 되돌아간다**(②경로) — 있는 답을 버리고
        보류로 떨어뜨리지 않는다. 직전 답변이 아예 없으면(①경로) 보류(abstain).
        """
        question = (state.get("standalone_question") or state.get("user_input") or "").strip()
        # ②경로로 들어온 경우에만 값이 있다(①경로는 애초에 답변이 없어서 여기 왔다).
        prior_answer = (state.get("composed_answer")
                        or (state.get("rag_result") or {}).get("final_answer") or "").strip()
        fallback_route = "rag3x" if prior_answer else "abstain"

        cur_settings = getattr(ctx, "settings", settings)
        if getattr(cur_settings, "web_search_scope", "in_domain_unresolved") != "any_unresolved":
            _progress("web", "웹에서 찾아봐도 되는 질문인지 확인하고 있어요…")
            verdict = _domain_gate(question)
            if verdict is not True:
                # 판정 불가(LLM 미응답)도 호출하지 않는다 — 확인되지 않은 지출을 만들지 않는다.
                reason = ("상담 범위 밖 질문 → 웹검색 안 함" if verdict is False
                          else "도메인 판정 불가(LLM 미응답) → 웹검색 안 함")
                _node_meta({"web_domain_gate": verdict, "web_called": False},
                           tags=["web_gate:blocked"])
                return {
                    "route": fallback_route,
                    "route_reason": reason,
                    "trace": _trace(state, "web_search_answer", reason),
                }
            _node_meta({"web_domain_gate": True}, tags=["web_gate:pass"])

        _progress("web", "웹에서 관련 정보를 찾고 있어요…")
        prior_text = prior_answer if prior_answer else "(내부 문서에서 생성된 사전 답변 없음 - RAG 무응답)"
        system = (
            ctx.prompts.render_optional("web_search", prior_answer=prior_text)
            if ctx.prompts is not None
            else ""
        )
        t0 = time.time()
        res = ctx.web_provider.search_and_answer(question, context={"system": system or None})
        timings = dict(state.get("timings") or {})
        timings["web_s"] = time.time() - t0
        _node_meta(
            {
                "web_provider": res.get("provider"),
                "web_model": res.get("model"),
                "web_sources": len(res.get("sources") or []),
                "web_usage": res.get("usage"),
                "web_note": res.get("note"),
            },
            tags=[f"web_answer:{'ok' if (res.get('answer') or '').strip() else 'empty'}"],
        )
        got = bool((res.get("answer") or "").strip())
        route = "web_search" if got else fallback_route
        return {
            "web_result": res,
            "route": route,
            "route_reason": ("웹검색 답변 채택" if got
                             else f"웹검색 무응답({res.get('note')}) → {fallback_route}"),
            "timings": timings,
            "trace": _trace(
                state, "web_search_answer",
                f"web provider={res.get('provider')}, enabled={res.get('enabled')}, "
                f"출처 {len(res.get('sources') or [])}건 → route={route}",
            ),
        }

    # ---------- 9.5 compose_answer (Phase 4, 근거 종합 답변 작성) ----------
    def _related_faq_buttons(state: ChatState, seen_fids: list[str], seen_qs: list[str]) -> list[dict]:
        """현재 질문과 연관된 다른 FAQ(최대 2개). FAQ 답변의 후속 버튼과 합성 프롬프트의 [연관 참고 항목]에 쓴다.

        [기준 A] 단순 단어 1개 겹침(0.08~0.18)으로 인한 무관 추천을 막기 위해 0.22(fuzz 0.72) 이상만.
        '같은 질문'이 아니라 '다음에 볼 만한 주제'라서 비슷한 FAQ 하한(0.5)보다 낮다 — 파일럿에서
        관련 있는 다음 주제가 0.27~0.40 이었다(예: 증속 기준 → 회선 속도 종류 0.274).
        """
        norm_q = state.get("normalized_question") or state.get("raw_question") or ""
        curr_matcher = _get_matcher()
        if not norm_q or not curr_matcher:
            return []
        matched_id = (state.get("scenario_match") or {}).get("matched_id")
        is_semantic = bool(getattr(curr_matcher, "_ready", False)
                           or (state.get("scenario_match") or {}).get("scale") == "semantic")
        min_rel_score = 0.22 if is_semantic else 0.72
        try:
            cands = curr_matcher.top_candidates(norm_q, k=8) or []
        except Exception:  # noqa: BLE001
            return []
        out: list[dict] = []
        for c in cands:
            fid = c.get("faq_id")
            q_text = (c.get("question") or "").strip()
            if not fid or fid == matched_id or fid in seen_fids or float(c.get("score") or 0.0) < min_rel_score:
                continue
            if not q_text or _is_duplicate_topic(q_text, seen_qs + [b["question"] for b in out]):
                continue
            out.append({"faq_id": fid, "question": q_text, "score": c.get("score")})
            if len(out) >= 2:
                break
        return out

    def _build_related_context(
        state: ChatState,
        route: str,
        seen_fids: list[str],
        seen_qs: list[str],
    ) -> tuple[str, bool]:
        """[기준 A] 고신뢰 연관 FAQ 후보(semantic >= 0.22) 및 유효 RAG 보조 근거만 엄선해 조립한다."""
        items: list[str] = []
        curr_faq = _get_faq()
        for c in _related_faq_buttons(state, seen_fids, seen_qs):
            entry = curr_faq.get(c["faq_id"]) if curr_faq else None
            ans_preview = ""
            if entry and getattr(entry, "answer", ""):
                raw_a = " ".join(entry.answer.split())
                ans_preview = (
                    f" (핵심내용: {raw_a[:120]}...)"
                    if len(raw_a) > 120
                    else f" (핵심내용: {raw_a})"
                )
            items.append(f"- 연관 FAQ: {c['question']}{ans_preview}")

        if route == "rag3x":
            rag = state.get("rag_result") or {}
            sel_pages = rag.get("selected_pages") or []
            seen_docs: set[str] = set()
            if sel_pages:
                first_p = sel_pages[0]
                first_key = f"{(first_p.get('document_name') or '').strip()}:{first_p.get('page_number')}"
                seen_docs.add(first_key)
            for p in sel_pages[1:4]:
                dname = (p.get("document_name") or "").strip()
                pnum = p.get("page_number")
                p_score = p.get("score")
                if p_score is not None and float(p_score) < 0.15:
                    continue
                if dname and f"{dname}:{pnum}" not in seen_docs:
                    seen_docs.add(f"{dname}:{pnum}")
                    items.append(f"- 함께 검색된 보조 근거 문서: {dname} (p.{pnum})")

        if not items:
            return (
                "(유의미한 별도 연관 후보 없음 — 본문(<details>)에서 이미 설명한 내용을 억지로 쪼개어 중복 질문하지 말고, "
                "본문에 다루지 않은 확실한 추가 주제가 없다면 <followup> 및 <followup_options> 태그를 생략하세요)",
                False,
            )
        return "\n".join(items), True

    def compose_answer(state: ChatState) -> dict:
        """FAQ 원문 / RAG 초안을 근거 기반으로 재구성해 composed_answer 에 담는다.

        - 시나리오 버튼 종단답변은 이 노드를 타지 않는다(결정론 절차 안내 원문 유지).
        - 합성 후 **결정론 숫자/코드 대조**(LLM 0회)로 근거 밖 수치가 생기면 합성을 폐기하고
          원문/초안을 그대로 쓴다(composer_fallback 에 사유 기록).
        """
        route = state.get("route")
        if route not in ("faq", "rag3x"):
            return {}
        enabled = (settings.composer_faq_enabled if route == "faq"
                   else settings.composer_rag_enabled)
        if not enabled or ctx.llm is None or ctx.prompts is None:
            return {"composed": False}

        question = (state.get("standalone_question") or state.get("user_input") or "").strip()
        history_summary = _format_history((state.get("messages") or [])[:-1], limit_chars=800)
        seen_fids, seen_qs = _collect_session_seen(state)
        related_context, has_valid_related = _build_related_context(state, route, seen_fids, seen_qs)
        already_discussed = (
            "\n".join(f"- {q}" for q in seen_qs[-15:])
            if seen_qs
            else "(없음 — 첫 질문)"
        )

        if route == "faq":
            base = (state.get("original_answer") or state.get("final_answer") or "").strip()
            if not base:
                return {"composed": False}
            evidence_text = base
            name = "composer_faq"
        else:
            rag = state.get("rag_result") or {}
            base = (rag.get("final_answer") or "").strip()
            evidence_text = rag.get("answer_context") or ""
            if not base:
                return {"composed": False}
            name = "composer_rag"

        # [기준 B] 단답형·단순 사실 확인 질문인 경우 후속 질문 생성을 원천 생략
        skip_followup = _is_simple_factual_turn(question, base)
        if skip_followup:
            related_context = "(단답형·단순 사실 확인 질문이므로 <followup> 및 <followup_options> 태그를 절대 출력하지 마세요)"

        if route == "faq":
            prompt = ctx.prompts.render(
                name, question=question, original_answer=base,
                history_summary=history_summary, related_context=related_context,
                already_discussed=already_discussed,
            )
        else:
            prompt = ctx.prompts.render(
                name, question=question, answer=base,
                evidence_text=evidence_text, history_summary=history_summary,
                related_context=related_context,
                already_discussed=already_discussed,
            )

        # 추가 페르소나/응답정책은 기존 composer 파일과 분리된 선택적 확장이다.
        # 파일이 없거나 환경변수로 끄면 위에서 만든 기존 prompt를 그대로 사용한다.
        persona_text, persona_files = _render_persona_prompts(ctx, route)
        if persona_text:
            prompt = f"{persona_text}\n\n{prompt}"

        # FAQ 및 로컬 Ollama RAG 경로는 경량 고속 모델(기본: qwen2.5:3b) 전담 호출로 1~2초대 초고속 합성 달성
        if route == "faq":
            model_to_use = settings.faq_composer_model
        elif settings.rag_backend == "ollama":
            model_to_use = getattr(settings, "rag_composer_model", "qwen2.5:3b")
        else:
            model_to_use = None  # Gemini API 백엔드일 때는 초고속 Gemini Flash(1.4초) 자동 적용

        _progress("compose", "찾은 근거를 종합해 답변을 정리하고 있어요…")
        t0 = time.time()
        try:
            out = ctx.llm.chat(prompt, model=model_to_use) if model_to_use else ctx.llm.chat(prompt)
        except TypeError:
            out = ctx.llm.chat(prompt)
        timings = dict(state.get("timings") or {})
        timings["compose_s"] = time.time() - t0

        if not out:
            return {"composed": False, "composer_fallback": "LLM 미응답 → 원문 유지",
                    "timings": timings,
                    "trace": _trace(state, "compose_answer", "합성 실패(LLM 미응답) → 원문 유지")}

        # 검증 컨텍스트 = 근거 + 초안 + **프롬프트 원본 템플릿**.
        # 템플릿에는 우리가 고정으로 넣은 안내 상수(예: 지원센터 1899-0979)가 들어 있다.
        # 이를 빼면 모델이 지시를 따라 그 번호를 인용했을 때 '근거 밖 수치'로 오탐해
        # 정상 합성을 폐기한다(실측으로 확인). 템플릿은 치환 전이라 사용자 입력은 포함되지 않는다.
        try:
            template_text = ctx.prompts.load(name).template
        except Exception:  # noqa: BLE001
            template_text = ""
        unsupported = _unsupported_claims(out, f"{evidence_text}\n{base}\n{related_context}\n{template_text}")
        meta = {"composer": name, "route": route, "unsupported": unsupported[:5]}
        meta["persona_prompts_enabled"] = bool(persona_files)
        meta["persona_prompt_files"] = persona_files
        meta.update(ctx.prompts.meta(name) if ctx.prompts else {})
        if unsupported:
            _node_meta(meta, tags=["composed:fallback"])
            return {
                "composed": False,
                "composer_fallback": f"근거 밖 수치 {unsupported[:5]} 발견 → 합성 폐기",
                "timings": timings,
                "trace": _trace(state, "compose_answer",
                                f"합성 폐기(근거 밖 수치 {unsupported[:3]}) → 원문 유지"),
            }
        # 2026-07-27(작업 9): RAG 경로는 문장별 출처 표기 [p53] 을 실제 근거와 대조해 정리한다.
        citations: list[int] = []
        if route == "rag3x":
            rag = state.get("rag_result") or {}
            out, citations = _clean_citations(out, rag.get("evidence") or [])
            meta["citations"] = citations
        elif route == "faq":
            # FAQ 톤앤매너 및 어체 일관성 보정 (Gemma 표준 상담체와 100% 동기화)
            # 0. 모델이 프롬프트의 헤더 메타데이터를 복사 출력한 경우 완전 스트립
            out = re.sub(r"\[(질문|답변|상담원\s*답변|핵심\s*요약|공식\s*모범답변)\].*?(\n|$)", "", out)
            if question:
                escaped_q = re.escape(question)
                out = re.sub(rf"^(질문\s*:\s*)?{escaped_q}\s*", "", out, flags=re.IGNORECASE).strip()
            out = re.sub(r"^\[상담원\s*답변\]\s*", "", out, flags=re.IGNORECASE).strip()

            # 1. 호칭 정규화
            out = out.replace("우리 학교", "소속 학교")
            # 2. 어미 통일 (구어체 / 추측형 -> 표준 상담 경어체)
            out = re.sub(r"([가-힣]+)있어요\.", r"\1있습니다.", out)
            out = re.sub(r"([가-힣]+)해요\.", r"\1합니다.", out)
            out = re.sub(r"([가-힣]+)돼요\.", r"\1됩니다.", out)
            out = re.sub(r"([가-힣]+)받을 수 있어요\.", r"\1받으실 수 있습니다.", out)
            out = re.sub(r"좋을\s*것\s*(같습니다|같아요)\.", "권장합니다.", out)
            # 3. 불필요한 사족/인사말 제거
            out = re.sub(r"^(네,?\s*안녕하세요[\.!\s]*|안녕하세요[\.!\s]*|네,?\s*)", "", out).strip()
            out = re.sub(r"(감사합니다[\.!\s]*|좋은\s*하루\s*되세요[\.!\s]*)$", "", out).strip()

            # 4. <summary>, <details>, <followup> 태그 분리 및 결합
            summary_match = re.search(r"<summary>(.*?)</summary>", out, re.DOTALL | re.IGNORECASE)
            details_match = re.search(r"<details>(.*?)</details>", out, re.DOTALL | re.IGNORECASE)
            followup_match = re.search(r"<followup>(.*?)</followup>", out, re.DOTALL | re.IGNORECASE)
            followup_opts_match = re.search(
                r"<followup_options>(.*?)</followup_options>", out, re.DOTALL | re.IGNORECASE
            )
            followup_text = followup_match.group(1).strip() if followup_match else ""
            followup_opts_raw = followup_opts_match.group(1).strip() if followup_opts_match else ""

            if summary_match:
                summary_text = summary_match.group(1).strip()
                details_text = details_match.group(1).strip() if details_match else base
            else:
                out_without_followup = re.sub(
                    r"<followup>.*?</followup>|<followup_options>.*?</followup_options>",
                    "",
                    out,
                    flags=re.DOTALL | re.IGNORECASE,
                ).strip()
                lines = [
                    l.strip()
                    for l in out_without_followup.splitlines()
                    if l.strip() and not l.strip().startswith("<")
                ]
                summary_text = lines[0] if lines else out_without_followup.strip()
                details_text = base  # 관리자 검증 공식 모범답변 원문을 <details>에 무손실 보존

            out = f"<summary>{summary_text}</summary>\n<details>{details_text}</details>"
            if followup_text:
                out += f"\n<followup>{followup_text}</followup>"
            if followup_opts_raw:
                out += f"\n<followup_options>\n{followup_opts_raw}\n</followup_options>"

        # [공통 후처리] <followup> 및 <followup_options> 2개 개별 버튼 보장 & 세션 내 중복 추천(순환) 필터링
        fu_m = re.search(r"<followup>(.*?)</followup>", out, re.DOTALL | re.IGNORECASE)
        fu_opt_m = re.search(r"<followup_options>(.*?)</followup_options>", out, re.DOTALL | re.IGNORECASE)
        if fu_m or fu_opt_m:
            base_out = re.sub(
                r"\s*<followup>.*?</followup>|\s*<followup_options>.*?</followup_options>",
                "",
                out,
                flags=re.DOTALL | re.IGNORECASE,
            ).strip()

            if skip_followup:
                # [기준 B] 단답형·단순 사실 확인 질문이면 후속 말풍선 무조건 제거
                out = base_out
            else:
                fu_txt = fu_m.group(1).strip() if fu_m else ""
                fu_opt_txt = fu_opt_m.group(1).strip() if fu_opt_m else ""
                raw_opts = _extract_followup_options(fu_txt, fu_opt_txt)

                valid_opts: list[str] = []
                for opt in raw_opts:
                    if not _is_duplicate_topic(opt, seen_qs + valid_opts):
                        valid_opts.append(opt)

                if valid_opts:
                    if len(valid_opts) == 1 and len(raw_opts) > 1:
                        # 2개 중 1개가 이미 다룬 질문이라 제외된 경우, 남은 1개 주제에 맞게 안내 문구도 정돈
                        t_clean = re.sub(
                            r"^네,\s*|\s*에\s*대해(?:서)?\s*알려주세요[.!?]?$", "", valid_opts[0]
                        ).strip()
                        fu_txt = (
                            f"관련된 내용으로는 {t_clean}과 같은 내용이 있습니다. "
                            f"혹시 해당 내용에 대해서도 함께 안내해 드릴까요?"
                        )
                    elif not fu_txt:
                        t_list = [
                            re.sub(r"^네,\s*|\s*에\s*대해(?:서)?\s*알려주세요[.!?]?$", "", o).strip()
                            for o in valid_opts
                        ]
                        joined_t = "이나 ".join(t_list)
                        fu_txt = (
                            f"관련된 내용으로는 {joined_t}과 같은 내용이 있습니다. "
                            f"혹시 해당 내용에 대해서도 함께 안내해 드릴까요?"
                        )
                    opts_block = "\n".join(valid_opts)
                    out = f"{base_out}\n<followup>{fu_txt}</followup>\n<followup_options>\n{opts_block}\n</followup_options>"
                    for vo in valid_opts:
                        if vo not in seen_qs:
                            seen_qs.append(vo)
                else:
                    # 새로 추천할 주제가 모두 이전 턴과 중복이면 <followup> 자체를 제거하여 무한 순환 차단
                    out = base_out

        _node_meta(meta, tags=["composed:ok"])
        return {
            "composed": True,
            "composed_answer": out,
            "citations": citations,
            "seen_faq_ids": seen_fids,
            "seen_questions": seen_qs,
            "timings": timings,
            "trace": _trace(state, "compose_answer",
                            f"{name} 합성 채택(len={len(out)}, 출처 {len(citations)}쪽)"),
        }

    # ---------- 9.6 answer_grader (Phase 4, 해결도 판정 + 에스컬레이션) ----------
    def answer_grader(state: ChatState) -> dict:
        """답변이 질문을 해결했는지 판정.

        - FAQ 경로: 미해결이면 RAG 로 1회 에스컬레이션(기존 동작).
        - RAG 경로(2026-07-27 신설): 판정만 하고 **재시도는 하지 않는다**(지연·루프 방지).
          미해결이면 경고 문구를 덧붙이고 confidence 를 낮춘다.
        """
        route = state.get("route")
        # 건너뛸 때는 grader_verdict 를 덮어쓰지 않는다 — 에스컬레이션으로 RAG 재시도 중이면
        # 1차(FAQ) 판정 기록이 최종 상태에 남아야 관측 가능하다.
        if (not settings.grader_enabled or route not in ("faq", "rag3x")
                or ctx.llm is None or ctx.prompts is None):
            return {"_escalate": False}

        # FAQ 및 RAG 경로: 이미 검증이 끝난 경로이므로 불필요한 후단 중복 채점 생략 (로컬 44초 / API 2초 제거)
        if route in ("faq", "rag3x"):
            _node_meta({"grader_verdict": "resolved", "escalate": False, "bypass": True},
                       tags=[f"grader:bypass:{route}"])
            return {
                "grader_verdict": "resolved",
                "_escalate": False,
                "trace": _trace(state, "answer_grader", f"{route} 답변 완료 → 후단 중복 채점 생략"),
            }

        answer = (state.get("composed_answer") or state.get("final_answer") or "").strip()
        question = (state.get("standalone_question") or state.get("user_input") or "").strip()
        if not answer:
            return {"_escalate": False}

        _progress("grade", "답변이 질문을 해결했는지 확인하고 있어요…")
        raw = (ctx.llm.chat(ctx.prompts.render("answer_grader", question=question, answer=answer))
               or "").upper()
        # 주의: "UNRESOLVED" 안에 "RESOLVED" 가 포함되므로 반드시 UNRESOLVED 를 먼저 검사.
        if "UNRESOLVED" in raw:
            verdict = "unresolved"
        elif "RESOLVED" in raw:
            verdict = "resolved"
        else:
            verdict = None

        # RAG 경로는 에스컬레이션하지 않는다 — 같은 질문으로 RAG 를 다시 돌리면 결과가 같고
        # 지연만 2배가 된다(캐시가 있으면 완전히 동일). 판정 결과만 사용자에게 surface 한다.
        if route == "rag3x":
            _node_meta({"grader_verdict": verdict, "escalate": False},
                       tags=[f"grader:{verdict or 'unknown'}"])
            out: dict = {"grader_verdict": verdict, "_escalate": False,
                         "trace": _trace(state, "answer_grader", f"RAG 판정={verdict or 'unknown'}")}
            if verdict == "unresolved":
                out["confidence"] = "low"
                # 같은 뜻의 저신뢰 경고가 이미 있으면 이 경고로 바꾼다(화면에 두 번 보이지 않게).
                out["warnings"] = [w for w in (state.get("warnings") or []) if w != LOW_CONF_WARNING] + [
                    "이 답변이 질문의 핵심을 충분히 다루지 못했을 수 있습니다. "
                    "질문을 더 구체적으로 다시 물어보시거나, 담당 선생님 또는 "
                    "스쿨넷 서비스 지원센터(1899-0979)로 문의해 주세요."
                ]
            return out

        escalate = verdict == "unresolved" and int(state.get("escalate_budget") or 0) > 0
        _node_meta({"grader_verdict": verdict, "escalate": escalate},
                   tags=[f"grader:{verdict or 'unknown'}"])
        if escalate:
            return {
                "grader_verdict": verdict,
                "_escalate": True,
                "escalate_budget": 0,          # 1회로 제한(무한루프 방지)
                "composed_answer": None,       # RAG 경로에서 새로 합성
                "composed": False,
                "trace": _trace(state, "answer_grader", "FAQ 답변 미해결 → RAG 재시도(1회)"),
            }
        return {
            "grader_verdict": verdict,
            "_escalate": False,
            "trace": _trace(state, "answer_grader", f"판정={verdict or 'unknown'}"),
        }

    # ---------- 10. final_formatter ----------
    def _is_out_of_scope(state: ChatState) -> bool:
        """보류 질문이 상담 범위 밖인지(6단계). 웹검색 도메인 게이트가 이미 막았으면 그 판정을 쓰고,
        아니면 FAQ 점수가 거의 0인 경우에만 같은 게이트(LLM 1회)를 돌린다.
        보정 자료상 범위 밖 질문의 FAQ 1위 점수는 최대 0.003, 범위 안 질문은 0.025 이상도 있다."""
        if "상담 범위 밖 질문" in (state.get("route_reason") or ""):
            return True
        cur = getattr(ctx, "settings", settings)
        max_score = float(getattr(cur, "out_of_scope_max_faq_score", 0.05))
        if max_score <= 0:
            return False
        best = (state.get("scenario_match") or {}).get("best_score")
        if best is None or float(best) >= max_score:
            return False
        question = (state.get("standalone_question") or state.get("user_input") or "").strip()
        if not question:
            return False
        try:
            verdict = _domain_gate(question)
        except Exception:  # noqa: BLE001 — 판정 실패는 일반 보류 안내로
            verdict = None
        _node_meta({"out_of_scope_gate": verdict}, tags=[f"scope_gate:{verdict}"])
        return verdict is False

    def final_formatter(state: ChatState) -> dict:
        route = state.get("route")
        out: dict = {}

        composed_answer = state.get("composed_answer")

        if route in ("scenario", "faq"):
            # scenario_answer 가 이미 final_answer/source_meta 를 채움 — 그대로 유지.
            # 단 FAQ 합성이 채택됐으면 표시 답변만 교체(원문은 original_answer 로 동봉).
            out["evidence"] = []
            out["verification"] = None
            if route == "faq" and composed_answer:
                out["final_answer"] = composed_answer
        elif route == "rag3x":
            rag = state.get("rag_result") or {}
            # 2026-07-27: answer_grader(RAG 경로)가 unresolved 로 판정하면 그 결과가 우선한다.
            # rag3x 내부 confidence 는 근거 정합성(숫자대조·groundedness)만 보고, 질문을
            # 실제로 해결했는지는 보지 않기 때문이다.
            conf = rag.get("confidence") or "unknown"
            if state.get("grader_verdict") == "unresolved":
                conf = "low"
            out.update(
                final_answer=composed_answer or rag.get("final_answer"),
                answer_path=rag.get("answer_path") or "none",
                answer_source="rag3x",
                confidence=conf,
                evidence=rag.get("evidence") or [],
                verification=rag.get("verification"),
                options=[],
                source_meta={
                    "type": "rag3x",
                    "run_id": rag.get("run_id"),
                    "rerank_top_score": rag.get("rerank_top_score"),
                    "route_reason": rag.get("route_reason"),
                    "selected_pages": rag.get("selected_pages"),
                    "metrics": rag.get("metrics"),
                },
            )
        elif route == "web_search":
            web = state.get("web_result") or {}
            web_answer = (web.get("answer") or "").strip()
            if not web_answer:
                # 웹검색까지 실패/무응답 — 빈 말풍선 대신 보류 안내를 낸다.
                out.update(
                    final_answer=ABSTAIN_MESSAGE,
                    answer_path="none",
                    answer_source="none",
                    confidence="abstain",
                    evidence=[],
                    verification=None,
                    options=[],
                    source_meta={"type": "abstain", "web_note": web.get("note")},
                )
            else:
                out.update(
                    final_answer=web_answer,
                    answer_path="web",
                    answer_source="web",
                    confidence="unknown",
                    evidence=[],
                    verification=None,
                    options=[],
                    # 이전 경고(저신뢰·미해결)는 **버려진 RAG 초안**에 대한 것이라 그대로 두면
                    # 지금 보여 주는 웹 답변을 잘못 설명하게 된다 → 웹 경고로 교체한다.
                    warnings=[
                        "이 답변은 내부 자료가 아닌 **웹 검색 결과**를 근거로 작성되었습니다. "
                        "학교 실제 환경·규정과 다를 수 있으니 아래 출처를 확인하시고, 정확한 조치는 "
                        "담당 선생님이나 스쿨넷 서비스 지원센터(1899-0979)에 확인하시기 바랍니다."
                    ],
                    source_meta={
                        "type": "web",
                        "provider": web.get("provider"),
                        "model": web.get("model"),
                        "sources": web.get("sources"),
                        "search_queries": web.get("search_queries"),
                        # Google 검색 grounding 약관상 함께 표시해야 하는 '검색 추천' HTML
                        "search_entry_point": web.get("search_entry_point"),
                        "usage": web.get("usage"),
                        "note": web.get("note"),
                    },
                )
        else:  # abstain
            out_of_scope = _is_out_of_scope(state)
            out.update(
                final_answer=OUT_OF_SCOPE_MESSAGE if out_of_scope else ABSTAIN_MESSAGE,
                answer_path="none",
                answer_source="none",
                confidence="abstain",
                evidence=[],
                verification=None,
                options=[],
                source_meta=({"type": "abstain", "scope": "out_of_domain"} if out_of_scope
                             else {"type": "abstain"}),
            )

        timings = dict(state.get("timings") or {})
        started = state.get("_turn_started_at") or time.time()
        total = time.time() - started
        timings["total_s"] = total
        out["timings"] = timings

        # 후속 버튼 결정(2026-12-10, 5단계): 버튼은 여기 한 곳에서 정하고 clarify.candidates 로만 보낸다.
        # 답변 본문의 <followup>/<followup_options> 는 지운다(화면은 서버가 준 버튼을 그대로 쓴다).
        #   - 보류: 비슷한 FAQ(하한 0.5)만.
        #   - FAQ: 지정 후속(followup_ids) → 없으면 연관 FAQ 원문. LLM 추천은 쓰지 않는다 — 프롬프트의
        #     후보를 벗어나 답변 문장·프롬프트 틀을 버튼으로 만들었다(파일럿 8턴).
        #   - RAG·웹: 비슷한 FAQ(되묻기 OFF, 하한 0.5) → 남는 자리에 검사를 통과한 LLM 추천.
        #   - 단답형 사실 확인은 버튼 없음(FAQ 지정 후속은 예외).
        seen_fids, seen_qs = _collect_session_seen(state)
        ans_for_dedup = str(out.get("final_answer") or state.get("final_answer") or "")
        has_composed_followup = bool(
            re.search(r"<followup>|<followup_options>", ans_for_dedup, flags=re.IGNORECASE)
        )
        body = _FOLLOWUP_BLOCK_RE.sub("", ans_for_dedup).strip() if has_composed_followup else ans_for_dedup
        # compose_answer 가 이번 턴 LLM 추천을 '본 질문'에 미리 넣어 둔다. 자기 자신과 비교하지 않도록 빼고,
        # 실제로 보여 준 버튼만 아래에서 다시 넣는다.
        this_turn = {b for blk in re.findall(r"<followup_options>(.*?)</followup_options>", ans_for_dedup,
                                             flags=re.DOTALL | re.IGNORECASE)
                     for b in map(_format_followup_option_btn, blk.splitlines()) if b}
        seen_qs = [q for q in seen_qs if q not in this_turn]
        if has_composed_followup:
            out["final_answer"] = body

        q_for_fact = str(state.get("standalone_question") or state.get("user_input") or "")
        base_for_fact = str(
            state.get("original_answer")
            or (state.get("rag_result") or {}).get("final_answer")
            or body
        )
        is_simple_fact = _is_simple_factual_turn(q_for_fact, base_for_fact)

        norm_q = state.get("normalized_question") or state.get("raw_question") or ""
        match = dict(state.get("scenario_match") or {})
        abstained = out.get("confidence") == "abstain" and (out.get("source_meta") or {}).get("type") == "abstain"

        buttons: list[dict] = []
        if abstained:
            buttons = _abstain_faq_buttons(_get_matcher(), norm_q, match, settings, seen_fids)
        elif route == "faq":
            curr_faq = _get_faq()
            mid = match.get("matched_id")
            entry = curr_faq.get(mid) if (curr_faq and mid) else None
            for fid in (getattr(entry, "followup_ids", None) or []):
                nxt = curr_faq.get(fid)
                if nxt is not None and fid not in seen_fids and fid != mid:
                    buttons.append({"faq_id": fid, "question": nxt.question, "score": None})
            if not buttons and not is_simple_fact:
                buttons = _related_faq_buttons(state, seen_fids, seen_qs)
                # 질문 기준 연관 FAQ 는 리랭커 점수라 대개 비어 있다 → 답한 FAQ 와 가까운 FAQ 로 채운다(2026-12-17).
                if len(buttons) < 2 and mid and hasattr(_get_matcher(), "related_faqs"):
                    taken = set(seen_fids) | {b["faq_id"] for b in buttons} | {mid}
                    for c in _get_matcher().related_faqs(mid, k=4, exclude=taken):
                        if len(buttons) >= 2:
                            break
                        if _is_duplicate_topic(c["question"], seen_qs + [b["question"] for b in buttons]):
                            continue
                        buttons.append({"faq_id": c["faq_id"], "question": c["question"], "score": None})
        elif route in ("rag3x", "web_search") and not is_simple_fact:
            # 되묻기를 건너뛰고 문서 검색으로 보낸 구체 값 질문도, 고를 기회가 없었던 FAQ 후보를 버튼으로 남긴다.
            if route == "rag3x" and (not settings.clarify_enabled or state.get("clarify_bypassed")):
                buttons = _similar_faq_buttons(_get_matcher(), norm_q, match, settings, seen_fids)
            for opt in _llm_followup_options(ans_for_dedup):
                if len(buttons) >= 2:
                    break
                if (_is_duplicate_topic(opt, seen_qs + [b["question"] for b in buttons])
                        or _repeats_body(opt, body)):
                    continue
                buttons.append({"faq_id": None, "question": opt, "score": None})
        buttons = [dict(b) for b in buttons[:2]]

        for b in buttons:
            if b.get("faq_id") and b["faq_id"] not in seen_fids:
                seen_fids.append(b["faq_id"])
            if b["question"] not in seen_qs:
                seen_qs.append(b["question"])
        if buttons:
            out["clarify"] = {"candidates": buttons}

        out["seen_faq_ids"] = seen_fids
        out["seen_questions"] = seen_qs

        if route == "rag3x" and out.get("confidence") == "abstain" and out.get("final_answer"):
            out["final_answer"] = hedge_abstain_answer(out["final_answer"], out.get("evidence"))

        # 대화 메모리: 상담봇 최종 답변을 이력에 추가(빈 답변/시나리오 메뉴 텍스트도 포함).
        ans_text = out.get("final_answer")
        if ans_text is None:
            ans_text = state.get("final_answer")

        # Phase 3: 3차 사후 출력 누출 검증기 (Output Leak Guard & Fallback)
        if ans_text and getattr(ctx, "prompt_guard", None) is not None:
            sanitized = ctx.prompt_guard.sanitize_output(str(ans_text))
            if sanitized != str(ans_text):
                ans_text = sanitized
                out["final_answer"] = sanitized
                out["warnings"] = list(out.get("warnings") or []) + ["시스템 내부 정책에 따라 답변이 안전하게 조정되었습니다."]

        if ans_text:
            # 대화 기억에 보여 준 버튼을 번호와 함께 남긴다 — 다음 턴의 "2번이요"·"네" 해석(contextualize)용.
            # 재작성 프롬프트는 번호 선택·긍정 대답일 때만 이 목록을 쓴다. 규칙 없이 넣었을 때 무관한
            # 다음 질문까지 버튼 주제로 재작성됐고(파일럿 CL_DS3C 2턴), 빼면 "2번이요"를 못 풀었다(CL_DS3B 2턴).
            mem = str(ans_text)
            if buttons:
                mem += "\n<buttons>\n" + "\n".join(
                    f"{i}. {b['question']}" for i, b in enumerate(buttons, 1)) + "\n</buttons>"
            llm_btns = [b["question"] for b in buttons if not b.get("faq_id")]
            if llm_btns:
                listed = ", ".join(re.sub(r"^네,\s*|\s*에 대해 알려주세요$", "", q) for q in llm_btns)
                mem += (f"\n<followup>관련된 내용으로는 {listed}와 같은 내용이 있습니다. "
                        "혹시 해당 내용에 대해서도 함께 안내해 드릴까요?</followup>"
                        "\n<followup_options>\n" + "\n".join(llm_btns) + "\n</followup_options>")
            out["messages"] = [AIMessage(content=mem)]

        out["trace"] = _trace(state, "final_formatter", f"route={route}, total={total:.3f}s")

        try:
            from ..observability.langsmith import attach_run_metadata

            attach_run_metadata(
                {
                    "session_id": state.get("session_id"),
                    "scenario_id": state.get("scenario_id"),
                    "current_node_id": state.get("current_node_id"),
                    "route": route,
                    "route_reason": state.get("route_reason"),
                    "answer_source": out.get("answer_source") or state.get("answer_source"),
                    "scenario_match_score": state.get("scenario_match_score"),
                    "confidence": out.get("confidence") or state.get("confidence"),
                    "answer_path": out.get("answer_path") or state.get("answer_path"),
                    "elapsed_seconds": round(total, 3),
                    "rag_run_id": state.get("_rag_run_id"),
                },
                tags=[f"turn_route:{route}"],
            )
        except Exception:
            pass

        return out

    return {
        "normalize_input": normalize_input,
        "load_or_update_session": load_or_update_session,
        "scenario_action_handler": scenario_action_handler,
        "contextualize_query": contextualize_query,
        "scenario_matcher": scenario_matcher,
        "route_decider": route_decider,
        "clarify_node": clarify_node,
        "scenario_answer": scenario_answer,
        "rag3x_answer": rag3x_answer,
        "rag_result_evaluator": rag_result_evaluator,
        "web_search_answer": web_search_answer,
        "compose_answer": compose_answer,
        "answer_grader": answer_grader,
        "final_formatter": final_formatter,
    }
