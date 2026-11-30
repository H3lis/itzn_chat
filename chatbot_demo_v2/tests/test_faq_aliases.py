# -*- coding: utf-8 -*-
"""중복 FAQ 통합의 유사 질문(aliases) 지원 회귀 테스트 (2026-11-30).

통합 후 흡수된 FAQ 의 질문 표현으로 물어도 대표 FAQ 로 답해야 하고,
대표 FAQ 가 유사 질문 때문에 1·2위를 모두 차지해 되묻기가 생기면 안 된다.
"""
from __future__ import annotations

import json
from types import SimpleNamespace

import numpy as np

from chatbot_demo_v2.app.faq_service import FaqManager
from chatbot_demo_v2.scenario.loader import load_faq
from chatbot_demo_v2.scenario.matcher import ScenarioMatcher, SemanticScenarioMatcher, normalize_text
from chatbot_demo_v2.scenario.models import FaqEntry, FaqStore


def _entry(i, q, aliases=()):
    return FaqEntry(id=i, sheet=i.split(":")[0], row=int(i.split(":")[1]), no=1, question_type=None,
                    fault_type=None, question=q, question_normalized=normalize_text(q), answer=f"answer {i}",
                    aliases=list(aliases), aliases_normalized=[normalize_text(a) for a in aliases])


def _store():
    return FaqStore([
        _entry("무선망:3", "교실 AP(공유기)에 불이 하나도 안 들어와요.", aliases=["AP 전원이 안 들어옵니다."]),
        _entry("무선망:61", "AP 전원 어댑터는 어디에 있나요?"),
        _entry("학내망:2", "교실 컴퓨터 인터넷이 안 돼요."),
    ])


def test_유사_질문_정확일치는_대표_FAQ():
    st = _store()
    assert st.exact(normalize_text("AP 전원이 안 들어옵니다.")).id == "무선망:3"
    assert st.exact(normalize_text("교실 AP(공유기)에 불이 하나도 안 들어와요.")).id == "무선망:3"


def test_대표_질문이_유사_질문보다_우선():
    st = FaqStore([_entry("a:1", "같은 질문"), _entry("b:2", "다른 질문", aliases=["같은 질문"])])
    assert st.exact(normalize_text("같은 질문")).id == "a:1"


def test_문자유사도_후보에_같은_FAQ가_두번_나오지_않는다():
    m = ScenarioMatcher(_store(), threshold=0.90, margin=0.05)
    cands = m.top_candidates(normalize_text("AP 전원이 안 들어와요"), k=2)
    ids = [c["faq_id"] for c in cands]
    assert ids[0] == "무선망:3" and len(set(ids)) == len(ids)
    # 1·2위가 같은 FAQ(대표 질문+유사 질문)라 margin 0 으로 애매 판정되는 일이 없어야 한다
    assert m.match(normalize_text("AP 전원이 안 들어옵니다 요")).matched_id == "무선망:3"


class _Hit:
    def __init__(self, index, score):
        self.index, self.score = index, score


def test_의미유사도_FAQ별_최고점수만_남긴다():
    m = SemanticScenarioMatcher(_store(), threshold=0.80, margin=0.30)
    # 임베딩 행: 대표 질문, 다른 FAQ, 유사 질문(대표와 같은 id)
    m._ids = ["무선망:3", "무선망:61", "무선망:3"]
    m._questions = ["교실 ap 불", "ap 어댑터", "ap 전원이 안 들어옵니다"]
    m._mat = np.eye(3, dtype=np.float32)
    m._backend = SimpleNamespace(embed=lambda xs, is_query=True: [[1.0, 1.0, 1.0]])
    scores = {"교실 ap 불": 0.60, "ap 어댑터": 0.59, "ap 전원이 안 들어옵니다": 0.99}
    m._reranker = SimpleNamespace(rank=lambda q, docs: [_Hit(i, scores[d]) for i, d in enumerate(docs)])
    m._ready = True

    top = m._scored("ap 전원 안 들어와", 2)
    assert [t[0] for t in top] == ["무선망:3", "무선망:61"]
    assert top[0][2] == 0.99
    r = m.match("ap 전원 안 들어와")
    assert r.decision == "accept" and r.matched_id == "무선망:3"
    assert r.matched_question == "교실 AP(공유기)에 불이 하나도 안 들어와요."  # 답변·표시는 대표 FAQ


def test_로더가_유사_질문을_읽는다(tmp_path):
    p = tmp_path / "faq.json"
    p.write_text(json.dumps({"entries": [{
        "id": "무선망:3", "sheet": "무선망", "row": 3, "question": "q", "question_normalized": "q",
        "answer": "a", "aliases": [{"question": "AP 전원이 안 들어옵니다.",
                                    "question_normalized": "ap 전원이 안 들어옵니다", "merged_from": "무선망:50"}],
    }]}, ensure_ascii=False), encoding="utf-8")
    e = load_faq(p).get("무선망:3")
    assert e.aliases == ["AP 전원이 안 들어옵니다."]
    assert e.aliases_normalized == ["ap 전원이 안 들어옵니다"]


def test_FAQ_삭제시_유사_질문_임베딩도_모두_지운다(tmp_path):
    (tmp_path / "faq.json").write_text(json.dumps({"entries": [
        {"id": "a:1", "sheet": "a", "row": 1, "question": "q1", "question_normalized": "q1", "answer": "x"},
        {"id": "b:2", "sheet": "b", "row": 2, "question": "q2", "question_normalized": "q2", "answer": "y"},
    ]}), encoding="utf-8")
    (tmp_path / "faq_embeddings.json").write_text(json.dumps({
        "ids": ["a:1", "b:2", "a:1"], "questions": ["q1", "q2", "alias"],
        "normalized": ["q1", "q2", "alias"], "vectors": [[1], [2], [3]],
    }), encoding="utf-8")
    mgr = FaqManager(SimpleNamespace(faq_path=tmp_path / "faq.json", data_dir=tmp_path))
    assert mgr.delete_faq("a:1")
    emb = json.loads((tmp_path / "faq_embeddings.json").read_text(encoding="utf-8"))
    assert emb["ids"] == ["b:2"] and emb["questions"] == ["q2"]
    assert emb["normalized"] == ["q2"] and emb["vectors"] == [[2]] and emb["count"] == 1
