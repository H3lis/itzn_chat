"""답변 검증 (Phase 2, S7). 싼 것부터: 결정론 숫자/시리얼 대조 -> (vision) 전사-OCR diff -> groundedness LLM.

Phase 0-A/fact: VLM 전사는 숫자·시리얼·용어를 오독한다. 답변이 근거에 실재하지 않는 수치/코드를
주장하면 결정론적으로 잡아낸다(모델 호출 0). groundedness는 12b 짧은 호출(Phase 0-E: 12b 겸용,
스왑 0). LLM 판정 단독으로는 롤백을 유발하지 않고 신뢰도 태그만 부여한다(계획 §무한루프 규칙 4).
"""
from __future__ import annotations

import logging
import re
from typing import Any

from . import metrics
from .config import Config
from .models import Backend

logger = logging.getLogger(__name__)

# 숫자(콤마/소수 허용), 대문자+숫자 시리얼/코드, 전화번호
_NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")
_CODE_RE = re.compile(r"\b(?=[A-Z0-9]*[A-Z])(?=[A-Z0-9]*\d)[A-Z0-9]{4,}\b")

# === chatbot_demo_v2 수정 (2026-07-27) — vendoring 무수정 원칙의 예외 ===
# 원본은 "제공된 근거" 를 회피 마커로 뒀는데, 이는 answer.py PROMPT_TEXT_ANSWER 가 지시한
# 회피 문구("제공된 근거에서 확인할 수 없습니다")를 잡으려던 것이다. 그런데 모델이 정상 답변을
# **"제공된 근거에 따르면, ..."** 으로 시작하는 일이 잦아 정답이 통째로 회피로 오판됐다.
# 실측(LangSmith 8e0815cd): 정상 답변이 abstain 판정 → ① groundedness 검증 스킵(아래 L118)
# ② rollback_top1 발동 30.4초 낭비 후 같은 오탐으로 폐기 ③ 사용자에게 "신뢰도 낮음" 경고.
# → 프롬프트가 지시한 문구만 잡도록 좁히고, 길이 가드를 더한다.
_ABSTAIN_MARKERS = ("확인 불가", "확인할 수 없", "제공된 근거에서 확인", "찾을 수 없", "알 수 없")

# 마커가 있어도 답변이 이 길이를 넘으면 '전면 회피'가 아니라 '부분 유보'로 본다.
# ("...나머지 항목은 제공된 근거에서 확인할 수 없습니다" 로 끝나는 정상 답변 보호)
_ABSTAIN_MAX_CHARS = 160

PROMPT_GROUND = """아래 [근거]만 보고 [답변]이 근거로 뒷받침되는지 판정해라.
- 답변의 모든 수치·사실이 근거에서 확인되면: SUPPORTED
- 답변이 근거에 없는 수치·사실을 주장하면: NOT_SUPPORTED
- 답변이 "확인 불가"류로 답을 회피하면: ABSTAIN
반드시 위 셋 중 한 단어로만 답해라.

[근거]
{context}

[답변]
{answer}

판정:"""


def _norm_num(s: str) -> str:
    return s.replace(",", "").rstrip(".")


def extract_claims(text: str) -> tuple[set[str], set[str]]:
    nums = {m.group() for m in _NUM_RE.finditer(text)}
    codes = {m.group() for m in _CODE_RE.finditer(text)}
    return nums, codes


def check_claims_supported(answer: str, context: str) -> list[str]:
    """답변의 숫자/코드 토큰 중 근거 컨텍스트에 실재하지 않는 것(=미지원 주장) 리스트."""
    a_nums, a_codes = extract_claims(answer)
    ctx = context
    ctx_nc = context.replace(",", "")
    unsupported: list[str] = []
    for n in a_nums:
        digits = _norm_num(n).replace(".", "")
        if len(digits) < 3:  # 한두 자리(단계·순번 등)는 노이즈 -> 스킵
            continue
        if n in ctx or _norm_num(n) in ctx_nc:
            continue
        unsupported.append(n)
    for c in a_codes:
        if c in ctx:
            continue
        unsupported.append(c)
    return unsupported


# === chatbot_demo_v2 수정 (2026-12-17, 개선계획 4-3) — 수치·조건 대조 ===
# 위 check_claims_supported 는 세 자리 이상 숫자가 근거에 '있는지'만 본다. '30분'·'1시간'·'5일'처럼
# 짧은 수치와 '이상/초과', '발생/통보 시점부터' 같은 조건은 보지 않았다. 아래는 시간·비율·횟수·신호세기
# 단위가 붙은 수치에 대해 단위, 비교 조건, 기준 시점이 근거와 어긋나는지 결정론적으로 본다(모델 호출 0).
# 근거 쪽에 대조할 표기가 없으면 판단하지 않는다(오탐 방지). 실측: 매뉴얼 RAG 답변 96건·파일럿 39건 오탐 0.
_UNITS = ["개월", "시간", "만원", "억원", "Gbps", "Mbps", "Kbps", "GHz", "MHz", "dBm", "dbm", "DBM",
          "km", "분", "일", "주", "년", "%", "회", "원", "Giga", "G", "M"]
_UNIT_ALT = "|".join(re.escape(u) for u in _UNITS)
# 부호(-)는 dBm 같은 음수 값용. 숫자 앞이 숫자·점·콤마면 다른 수의 일부이므로 제외.
_NU_RE = re.compile(rf"(?<![\d.,])(-)?(\d[\d,]*(?:\.\d+)?)\s*({_UNIT_ALT})(?![A-Za-z])")
_UNIT_CANON = {"dbm": "dBm", "DBM": "dBm", "Giga": "G", "Gbps": "G", "Mbps": "M"}
# 조건을 따지는 단위(시간·비율·횟수·신호세기). 금액·속도는 표 단위 표기(단위: 원) 때문에 생략이 잦다.
_COND_UNITS = {"개월", "시간", "분", "일", "주", "년", "%", "회", "dBm"}

_CMP_WORDS = {"이상": "ge", "부터": "ge", "초과": "gt", "넘": "gt", "이하": "le", "이내": "le",
              "까지": "le", "미만": "lt"}
_CMP_AFTER = re.compile(r"^[*※]*\s*(?:으로|로|의|을|를)?\s*(이상|이하|초과|미만|이내|까지|부터|넘)")
_SYM_AFTER = re.compile(r"^[*※]*\s*(>=|<=|≥|≤|>|<)")
_SYM = {">": "up", "<": "down", "≥": "ge", "≤": "le", ">=": "ge", "<=": "le"}
_DIR = {"ge": "up", "gt": "up", "le": "down", "lt": "down"}

_ANCHORS = "발생|통보|접수|신청|개통|청약|복구|요청|해지"
_ANCHOR_RE = re.compile(
    rf"({_ANCHORS})\s*(?:한|된|하는|되는)?\s*(?:시점|시각|시간|때|일|날)?\s*"
    r"(?:을\s*기준으로|를\s*기준으로|기준으로|으로부터|로부터|부터|이후|후)")


def _canon_unit(u: str) -> str:
    return _UNIT_CANON.get(u, u)


def _canon_num(sign: str | None, n: str) -> str:
    v = n.replace(",", "").rstrip(".")
    return ("-" if sign else "") + v


def _is_date_part(text: str, m: re.Match, n: str, u: str) -> bool:
    """연도('2031년', 문서명의 '23년')와 날짜의 일('8월 31일')은 조건 수치가 아니다."""
    if u == "년":
        try:
            return float(n.lstrip("-")) >= 15
        except ValueError:
            return False
    if u == "일":
        return re.search(r"\d\s*월\s*$", text[max(0, m.start() - 6):m.start()]) is not None
    return False


def _mentions(text: str):
    for m in _NU_RE.finditer(text):
        u = _canon_unit(m.group(3))
        n = _canon_num(m.group(1) if u == "dBm" else None, m.group(2))   # 부호는 dBm 에만 의미가 있다
        if not _is_date_part(text, m, n, u):
            yield m, n, u


def _cmp_after(text: str, end: int) -> str | None:
    tail = text[end:end + 12]
    m = _CMP_AFTER.match(tail)
    if m:
        return _CMP_WORDS[m.group(1)]
    m = _SYM_AFTER.match(tail)
    if m:
        return _SYM[m.group(1)]
    return None


def _anchor_before(text: str, start: int, span: int) -> str | None:
    window = text[max(0, start - span):start]
    found = list(_ANCHOR_RE.finditer(window))
    return found[-1].group(1) if found else None


def _cmp_ok(ans: str, ctx: set[str]) -> bool:
    """답의 비교어가 근거의 비교 표기들 중 하나와 양립하는가."""
    if ans in ctx:
        return True
    for c in ctx:
        if c in ("up", "down"):            # 기호(> <)는 방향만 안다
            if _DIR[ans] == c:
                return True
        elif c in ("ge", "le") and ans == c:
            return True
    return False


def check_condition_claims(answer: str, context: str) -> list[str]:
    """답변의 '수치+단위'가 근거와 단위·비교 조건·기산점이 어긋나는 경우 목록(사람이 읽을 문장)."""
    ctx_units: dict[str, set[str]] = {}
    ctx_cmp: dict[tuple[str, str], set[str]] = {}
    ctx_anchor: dict[tuple[str, str], set[str]] = {}
    ctx_near: dict[tuple[str, str], list[str]] = {}
    ctx_plain = re.sub(r"(?<=\d),(?=\d)", "", context)
    for m, n, u in _mentions(context):
        ctx_units.setdefault(n, set()).add(u)
        c = _cmp_after(context, m.end())
        if c:
            ctx_cmp.setdefault((n, u), set()).add(c)
        a = _anchor_before(context, m.start(), 45)
        if a:
            ctx_anchor.setdefault((n, u), set()).add(a)
        ctx_near.setdefault((n, u), []).append(context[max(0, m.start() - 80):m.start()])

    issues: list[str] = []
    seen: set[tuple] = set()
    for m, n, u in _mentions(answer):
        label = m.group(0).strip()
        if u not in _COND_UNITS:
            continue
        key = (n, u)
        units = ctx_units.get(n, set())
        if u not in units:
            total = len(re.findall(rf"(?<![\d.]){re.escape(n.lstrip('-'))}(?![\d.])", ctx_plain))
            with_unit = sum(1 for _, n2, _ in _mentions(context) if n2.lstrip('-') == n.lstrip('-'))
            bare = total > with_unit          # 단위 없이 쓰인 곳(표 칸 등)이 있으면 단위 생략으로 본다
            if not bare and ("unit", key) not in seen:
                seen.add(("unit", key))
                other = "·".join(sorted(units))
                issues.append(f"'{label}': 근거에는 " + (f"다른 단위({n}{other})로만 나옴" if units else "이 수치가 없음"))
            continue
        c = _cmp_after(answer, m.end())
        if c and c in _DIR and key in ctx_cmp and not _cmp_ok(c, ctx_cmp[key]) and ("cmp", key, c) not in seen:
            seen.add(("cmp", key, c))
            word = next(w for w, v in _CMP_WORDS.items() if v == c)
            issues.append(f"'{label} {word}': 근거의 조건 표기와 다름")
        a = _anchor_before(answer, m.start(), 30)
        # 표 칸 줄바꿈으로 '복구 시점으 … 로부터 1일'처럼 끊긴 근거가 있어, 답의 기준 단어가 근거의 같은
        # 수치 앞 80자 안에 한 번도 없을 때만 어긋남으로 본다.
        if (a and key in ctx_anchor and a not in ctx_anchor[key]
                and not any(a in w for w in ctx_near.get(key, [])) and ("anc", key, a) not in seen):
            seen.add(("anc", key, a))
            issues.append(f"'{label}': 기준 시점('{a}')이 근거('{'·'.join(sorted(ctx_anchor[key]))}')와 다름")
    return issues


def is_abstain(answer: str) -> bool:
    """답변이 '근거로 답할 수 없다'고 회피했는가.

    chatbot_demo_v2 수정(2026-07-27): 마커 단순 substring 검사는 오탐이 잦았다(위 주석 참조).
    마커가 있더라도 답변이 충분히 길면 실질 내용을 담은 것으로 보고 회피가 아니라고 판정한다.
    """
    a = (answer or "").strip()
    if not a:
        return True
    if not any(mk in a for mk in _ABSTAIN_MARKERS):
        return False
    return len(a) <= _ABSTAIN_MAX_CHARS


def groundedness(answer: str, context: str, backend: Backend, config: Config) -> str:
    """12b 짧은 호출로 supported/not_supported/abstain 판정."""
    model = config.verify_model or config.text_answer_model
    prompt = PROMPT_GROUND.format(context=context[: config.context_max_chars], answer=answer[:1500])
    raw = backend.chat_text(prompt, model=model).strip().upper()
    metrics.record_verify()
    if "NOT_SUPPORTED" in raw or "NOT SUPPORTED" in raw:
        return "not_supported"
    if "ABSTAIN" in raw:
        return "abstain"
    if "SUPPORTED" in raw:
        return "supported"
    return "unknown"


def verify_answer(
    answer: str,
    context: str,
    *,
    answer_path: str,
    transcription: str | None,
    ocr_text: str | None,
    backend: Backend,
    config: Config,
    run_groundedness: bool = True,
) -> dict[str, Any]:
    """검증 결과 dict. 결정론 신호(unsupported/abstain/ocr_mismatch)는 롤백 트리거, groundedness는 태그."""
    result: dict[str, Any] = {
        "abstain": is_abstain(answer),
        "unsupported_claims": check_claims_supported(answer, context),
        "condition_mismatches": check_condition_claims(answer, context),
    }
    # vision: 전사 vs MinerU OCR 텍스트 불일치(전사가 OCR에 없는 수치/코드)
    if answer_path == "vision" and transcription and ocr_text:
        result["transcription_ocr_mismatch"] = check_claims_supported(transcription, ocr_text)
    else:
        result["transcription_ocr_mismatch"] = []

    result["deterministic_ok"] = (
        not result["abstain"]
        and not result["unsupported_claims"]
        and not result["transcription_ocr_mismatch"]
        and not result["condition_mismatches"]
    )

    if run_groundedness and not result["abstain"]:
        result["groundedness"] = groundedness(answer, context, backend, config)
    else:
        result["groundedness"] = "skipped"
    # 신뢰도 태그: 결정론 통과 + groundedness supported면 high
    if result["deterministic_ok"] and result["groundedness"] in ("supported", "skipped"):
        result["confidence"] = "high"
    elif result["abstain"]:
        result["confidence"] = "abstain"
    else:
        result["confidence"] = "low"
    return result
