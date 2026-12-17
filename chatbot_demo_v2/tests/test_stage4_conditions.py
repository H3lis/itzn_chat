# -*- coding: utf-8 -*-
"""개선계획 4-3: 수치·단위·비교 조건·기준 시점 대조 (2026-12-17).

근거 문구는 5단계 제공 가이드 SLA 표와 무선 점검 안내의 실제 표기를 줄여 썼다.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

RAGCORE = Path(__file__).resolve().parents[1] / "ragcore"
if str(RAGCORE) not in sys.path:
    sys.path.insert(0, str(RAGCORE))
verify = pytest.importorskip("rag3.verify")
check = verify.check_condition_claims

CTX = ("< 품질기준 미충족한 경우 >\no 장애 발생 시점을 기준으로 30분 이내사업자가 이용기관에 통보\n"
       "o 장애통보 시간으로부터 1시간 이내 복구\no 1시간 초과∼3시간 이하 : 3일분 요금 보상\n"
       "· -72dbm > 매우 양호, -90 dbm이하 불량\n월 5일 이상 감면받은 경우\n"
       "대역폭 점유비율 70%* 이상\n- 4시간 초과 장애의 경우\n2026. 9. 1. ∼ 2031. 8. 31. (60개월)\n"
       "기관에 구두 보고하되, 장애복구 시점으\n장애복구 o 3시간 초과∼5시간 이하\n로부터 1일 이내에 결과 보고서")


@pytest.mark.parametrize("answer", [
    "장애 발생 시점으로부터 30분 이내에 통보하고, 통보 시점으로부터 1시간 이내에 복구합니다.",
    "-72dBm 초과면 매우 양호, -90dBm 이하는 불량입니다.",       # 원문 기호 '>' 는 방향만 본다
    "월 5일 이상 감면받으면 해지할 수 있습니다.",
    "점유비율 70% 이상이면 증속합니다.",                          # 각주 표시(*) 사이
    "4시간 초과 장애는 발전기로 대응합니다.",                      # 목록 기호 '-' 는 음수가 아니다
    "사업기간은 2026년 9월 1일부터 2031년 8월 31일까지 60개월입니다.",  # 날짜·연도는 대상 아님
    "복구 시점으로부터 1일 이내에 결과 보고서를 냅니다.",          # 표 칸 줄바꿈으로 끊긴 근거
    "1,818,000원입니다.",                                          # 금액은 표 단위 생략이 잦아 대상 아님
])
def test_근거와_맞는_답은_통과한다(answer):
    assert check(answer, CTX) == []


@pytest.mark.parametrize("answer, expect", [
    ("장애 통보 시점으로부터 30분 이내에 통보합니다.", "기준 시점('통보')"),
    ("1시간 이상 3시간 이하이면 3일분을 보상합니다.", "'1시간 이상'"),
    ("2시간 이내에 복구합니다.", "'2시간': 근거에는 이 수치가 없음"),
    ("-72dBm 미만이면 매우 양호합니다.", "'-72dBm 미만'"),
    ("월 5일 초과 감면 시 해지합니다.", "'5일 초과'"),
    ("30일 이내에 복구합니다.", "다른 단위(30분)"),
])
def test_어긋난_수치와_조건을_찾는다(answer, expect):
    issues = check(answer, CTX)
    assert len(issues) == 1 and expect in issues[0]


def test_근거에_조건_표기가_없으면_판단하지_않는다():
    assert check("3시간 이상 걸립니다.", "점검에는 3시간 정도가 걸린다") == []


def test_검증_결과에_불일치가_들어가고_결정론_통과가_깨진다():
    out = verify.verify_answer("2시간 이내에 복구합니다.", CTX, answer_path="text", transcription=None,
                               ocr_text=None, backend=None, config=None, run_groundedness=False)
    assert out["condition_mismatches"] and out["deterministic_ok"] is False
    assert out["confidence"] == "low"


def test_응답_정리에서_단계별_시간이_빠지지_않는다():
    """개선계획 4-4: normalize_rag_result 가 retrieve·answer·total 외 단계 시간도 넘긴다."""
    from chatbot_demo_v2.rag.adapter_util import normalize_rag_result

    raw = {"final_answer": "답", "metrics": {"timings_seconds": {
        "retrieve": 1.0, "grade": 0.5, "answer": 2.0, "verify": 0.3, "answer_regen": 1.1, "total": 5.0}}}
    ts = normalize_rag_result(raw, "run", lambda item, rank: {})["metrics"]["timings_seconds"]
    assert ts == {"retrieve": 1.0, "answer": 2.0, "total": 5.0, "grade": 0.5, "verify": 0.3, "answer_regen": 1.1}
