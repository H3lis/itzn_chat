"""정규화 엔진 과교정 회귀 테스트 (파일럿 3종 통합 결과 기준).

파일럿에서 재현된 4가지 과교정을 고정한다. 수정은 개선계획 3단계에서 한다.
그 전까지는 xfail(strict)로 두어, 수정되면 xfail 표시를 지우도록 강제한다.
"""
from __future__ import annotations

import pytest

from chatbot_demo_v2.robustness_tool.core import SpokenRobustnessEngine



@pytest.fixture(scope="module")
def engine() -> SpokenRobustnessEngine:
    return SpokenRobustnessEngine(backend=None, vocab_freq={})


def test_ip_not_typo_corrected(engine):
    assert engine.correct_typo("IP") == "IP"


@pytest.mark.parametrize("token", ["PC", "MAC", "DNS", "SSID", "AP"])
def test_other_ascii_tokens_kept(engine, token):
    assert engine.correct_typo(token) == token


def test_ip_kept_in_followup_click(engine):
    out = engine.run("네, IP와 MAC 정보에 대해 알려주세요")["final_query"]
    assert "IP" in out and "AP와" not in out


def test_verb_ending_not_replaced(engine):
    out = engine.run("속도를 증속해야 하는 기준이 궁금해요")["final_query"]
    assert "하는" in out and "설치" not in out


def test_separated_repeated_word_kept(engine):
    out = engine.run("통보는 몇 분 안에 하고 복구는 몇 시간인가요?")["final_query"]
    assert out.count("몇") == 2


def test_particle_fixed_after_synonym(engine):
    out = engine.run("랜썬 연결표가 뭐예요?")["final_query"]
    assert "선번장이" in out and "선번장가" not in out


def test_consecutive_stutter_still_removed(engine):
    """연속 반복 제거는 유지되어야 한다(3단계 수정 후에도 통과해야 함)."""
    assert engine.deduplicate_query("AP AP 불이 안 들어와요") == "AP 불이 안 들어와요"


# ── 3단계에서 추가로 확인한 과교정 사례 ─────────────────────────────
@pytest.mark.parametrize("query", [
    "인터넷이 느린 것 같아요",                    # 느린 → 느림 (활용형 교정)
    "비밀번호를 바꾸려면 어떻게 하면 되나요",       # 하면 → 화면
    "알았는데 다시 안돼요",                       # 알았는데 → 달았는데
    "'선번장' 양식 있나요?",                      # 따옴표 보존
    "와이파이6 지원하나요",                       # 숫자 붙은 토큰 보존
    "새 교실에 새 AP 설치",                       # 떨어진 반복 단어 보존
    "광케이블이 끊겼어요",                        # 조사 유실
])
def test_query_left_unchanged(engine, query):
    assert engine.run(query)["final_query"] == query


@pytest.mark.parametrize("query,expected", [
    ("와이파이가 안 돼요", "무선랜이 안 돼요"),
    ("와이파이는 어디서 설정해요", "무선랜은 어디서 설정해요"),
])
def test_synonym_particle_follows_batchim(engine, query, expected):
    assert engine.run(query)["final_query"] == expected


@pytest.mark.parametrize("query,expected", [
    ("인텨넷이 안돼요", "인터넷이 안돼요"),
    ("와ㅣ파이 안돼요", "무선랜 안돼요"),
    ("ㅇ녀결이 안돼요", "연결이 안돼요"),
])
def test_typo_recovery_still_works(engine, query, expected):
    assert engine.run(query)["final_query"] == expected


# ── 사전 항목 삭제(2026-12-14, 사전항목_영향 보고서) ─────────────────
# 크롬북→단말(기기 정보 손실), 교육망→스쿨넷(뜻이 다름), 인터넷 끊기→회선해지(장애가 해지로)는
# A/B 측정에서 답을 나쁘게 만들어 사전에서 뺐다.
@pytest.mark.parametrize("query", [
    "크롬북 와이파이 설정은 어디서 해요?",
    "업무망이랑 교육망은 뭐가 달라요?",
    "수업 중에 인터넷 끊기는 일이 잦아요",
])
def test_removed_dictionary_terms_kept(engine, query):
    out = engine.run(query)["final_query"]
    for term in ("크롬북", "교육망", "인터넷 끊기"):
        if term in query:
            assert term in out
    assert "회선해지" not in out


# ── 복합 동의어는 어절 경계에서만 바꾼다(2026-12-14) ──────────────────
@pytest.mark.parametrize("query", [
    "중학교 인터넷이 너무 느려요",          # 학교 인터넷 → '중학내망'
    "시교육청 인터넷 담당자 연락처 알려주세요",  # 교육청 인터넷 → '시스쿨넷'
    "유무선 장비 교체 주기가 궁금해요",        # 무선 장비 → '유AP'
    "학교 인터넷망 구성이 궁금해요",          # → '학내망망'
    "학교 인터넷전화가 안 돼요",             # → '학내망전화'
    "인터넷 선택은 어떻게 하나요?",          # 인터넷 선 → 'UTP케이블택'
    "인터넷 선로 공사 일정이 궁금해요",       # '로'는 받침 뒤 조사가 아님
    "인터넷 포트번호를 바꾸고 싶어요",        # → '아웃렛번호'
])
def test_compound_not_replaced_mid_word(engine, query):
    assert engine.run(query)["final_query"] == query


@pytest.mark.parametrize("query,expected", [
    ("학교 인터넷이 느려요", "학내망이 느려요"),
    ("교실 무선 공유기를 바꾸고 싶어요", "교실 AP를 바꾸고 싶어요"),
    ("인터넷 선이 빠졌어요", "UTP케이블이 빠졌어요"),
    ("인터넷 먹통이에요", "품질장애예요"),
    ("교육청 인터넷에서 막혔어요", "스쿨넷에서 막혔어요"),
])
def test_compound_replaced_at_word_boundary(engine, query, expected):
    assert engine.run(query)["final_query"] == expected
