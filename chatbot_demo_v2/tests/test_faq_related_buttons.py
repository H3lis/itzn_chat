# -*- coding: utf-8 -*-
"""FAQ 답변 뒤 '이어서 볼 FAQ' 버튼 (2026-12-17).

본시험 DS-4 시드 20개 중 17개가 FAQ 답변 뒤 버튼이 없었다. 질문 기준 연관 FAQ 는 리랭커 점수(다음 주제
0.001 안팎)라 0.22 하한을 넘지 못했다. 답한 FAQ 와 질문 임베딩이 가까운 FAQ 로 남는 자리를 채운다.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
import pytest

from chatbot_demo_v2.app.dependencies import build_context
from chatbot_demo_v2.rag.adapter_util import FakeRagAdapter
from chatbot_demo_v2.scenario.loader import load_faq
from chatbot_demo_v2.scenario.matcher import ScenarioMatcher, SemanticScenarioMatcher
from chatbot_demo_v2.scenario.models import MatchResult


@dataclass
class _Hit:
    index: int
    score: float


class _Reranker:
    """지정한 질문 쌍만 '같은 질문'으로 본다."""

    def __init__(self, same: set[str]):
        self.same = same

    def rank(self, query, docs):
        return [_Hit(i, 0.9 if d in self.same else 0.01) for i, d in enumerate(docs)]


def _vec(*xs):
    v = np.asarray(xs, dtype=np.float32)
    return v / np.linalg.norm(v)


def _semantic(settings, rows, same=()):
    """rows: [(faq_id, 벡터)] — 대표 질문 행이 먼저 오게 넣는다."""
    faq = load_faq(settings.faq_path)
    m = SemanticScenarioMatcher(faq, threshold=0.8, margin=0.3, settings=settings)
    m._ids = [fid for fid, _ in rows]
    m._questions = [faq.get(fid).question for fid, _ in rows]
    m._mat = np.stack([v for _, v in rows])
    m._reranker = _Reranker({faq.get(fid).question for fid in same})
    m._ready = True
    return m, faq


@pytest.fixture
def ids(settings):
    es = [e for e in load_faq(settings.faq_path).entries if not e.followup_ids]
    return [e.id for e in es[:6]]


def test_코사인_하한_이상만_가까운_순으로(settings, ids):
    a, b, c, d, *_ = ids
    m, _ = _semantic(settings, [(a, _vec(1, 0, 0)), (b, _vec(1, 0.3, 0)), (c, _vec(1, 0.8, 0)),
                                (d, _vec(0, 1, 0))])
    got = [x["faq_id"] for x in m.related_faqs(a, k=3)]
    assert got == [b, c]                      # d 는 코사인 0 → 제외, 자기 자신도 제외
    assert all(x["score"] >= 0.58 for x in m.related_faqs(a, k=3))


def test_리랭커가_같은_질문으로_보면_뺀다(settings, ids):
    a, b, c, *_ = ids
    m, _ = _semantic(settings, [(a, _vec(1, 0, 0)), (b, _vec(1, 0.1, 0)), (c, _vec(1, 0.5, 0))], same=[b])
    assert [x["faq_id"] for x in m.related_faqs(a)] == [c]


def test_제외_목록과_유사_질문_행(settings, ids):
    a, b, c, *_ = ids
    # a 의 유사 질문 행(같은 id)이 뒤에 있어도 대표 행 기준으로 계산하고, 결과에 a 가 다시 나오지 않는다.
    m, _ = _semantic(settings, [(a, _vec(1, 0, 0)), (b, _vec(1, 0.2, 0)), (c, _vec(1, 0.4, 0)),
                                (a, _vec(0, 1, 0))])
    assert [x["faq_id"] for x in m.related_faqs(a, exclude={b})] == [c]


def test_하한_0이면_끈다_그리고_문자_매처는_빈_목록(settings, ids):
    a, b, *_ = ids
    m, faq = _semantic(replace(settings, related_faq_min_cos=0.0), [(a, _vec(1, 0)), (b, _vec(1, 0.1))])
    assert m.related_faqs(a) == []
    assert ScenarioMatcher(faq, 0.9, 0.05).related_faqs(a) == []


# ---------- 그래프 ----------
_SHARED: dict = {}


@pytest.fixture(scope="module", autouse=True)
def _release_shared():
    yield
    _SHARED.clear()


def _ctx(settings):
    if not _SHARED:
        _SHARED["ctx"] = build_context(replace(settings, grader_enabled=False, clarify_enabled=False),
                                       rag_adapter=FakeRagAdapter(), llm=None)
    return _SHARED["ctx"]


def _wire(ctx, target, related):
    def match(norm):
        return MatchResult(decision="accept", decision_reason="테스트", best_score=0.99, second_score=0.0,
                           margin_observed=0.99, threshold=0.80, margin_required=0.30,
                           matched_id=target.id, matched_question=target.question,
                           matched_sheet=target.sheet, matched_row=target.row, scale="semantic")

    calls = []
    ctx.matcher.match = match
    # 질문 기준 후보는 정답 하나뿐(리랭커 실측과 같은 모양) → 기존 연관 FAQ 버튼은 비어 있다.
    ctx.matcher.top_candidates = lambda norm, k=2: [{"faq_id": target.id, "question": target.question,
                                                     "score": 1.0}][:k]

    def rel(fid, k=2, exclude=()):
        calls.append((fid, set(exclude)))
        return [{"faq_id": e.id, "question": e.question, "score": 0.7} for e in related if e.id not in exclude][:k]

    ctx.matcher.related_faqs = rel
    return calls


def _say(ctx, text, tid):
    return ctx.graph.invoke({"session_id": tid, "thread_id": tid, "input_type": "text", "user_input": text},
                            {"configurable": {"thread_id": tid}})


def _buttons(out):
    return [c.get("faq_id") for c in ((out.get("clarify") or {}).get("candidates") or [])]


def _plain(ctx):
    """단답형 사실 확인으로 분류되지 않는 FAQ."""
    from chatbot_demo_v2.graph.nodes import _is_simple_factual_turn
    return [e for e in ctx.faq.entries
            if not e.followup_ids and not _is_simple_factual_turn(e.question, e.answer)]


def test_FAQ_답변_뒤_답한_FAQ의_이웃을_버튼으로(settings):
    ctx = _ctx(settings)
    t, r1, r2, r3 = _plain(ctx)[10:14]
    calls = _wire(ctx, t, [r1, r2, r3])
    out = _say(ctx, t.question, "rel-1")
    assert out.get("route") == "faq"
    assert _buttons(out) == [r1.id, r2.id]
    assert calls and calls[0][0] == t.id and t.id in calls[0][1]


def test_이미_보여준_FAQ는_다음_턴에_권하지_않는다(settings):
    ctx = _ctx(settings)
    t, r1, r2, r3 = _plain(ctx)[20:24]
    _wire(ctx, t, [r1, r2, r3])
    assert _buttons(_say(ctx, t.question, "rel-2")) == [r1.id, r2.id]
    out = _say(ctx, t.question + " 다시 알려 주세요", "rel-2")
    assert r1.id not in _buttons(out) and r2.id not in _buttons(out)


def test_지정_후속이_있으면_그것을_쓴다(settings):
    ctx = _ctx(settings)
    login = ctx.faq.get("유무선통합관제:52")
    others = _plain(ctx)[30:32]
    calls = _wire(ctx, login, others)
    out = _say(ctx, login.question, "rel-3")
    assert _buttons(out) == login.followup_ids and not calls


@pytest.mark.parametrize("q, simple", [
    ("PoE로 AP 연결할 때 케이블은 최대 몇 m까지 써도 되나요?", True),
    ("게시판에 파일은 몇 개까지, 몇 MB까지 올릴 수 있어요?", True),
    ("인터넷이 느릴 때 어떻게 확인하나요?", False),
    ("현장접수 상태 중 조치중과 조치완료는 뭐가 다른가요?", False),
])
def test_수량_한도_질문은_단답형으로_보고_버튼을_달지_않는다(q, simple):
    from chatbot_demo_v2.graph.nodes import _is_simple_factual_turn
    assert _is_simple_factual_turn(q, "최대 100m까지 쓸 수 있어요.") is simple
