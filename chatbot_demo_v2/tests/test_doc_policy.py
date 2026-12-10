# -*- coding: utf-8 -*-
"""근거 문서 정책(ragcore/rag3/doc_policy.py) — 배경 문서·다른 사용자용 쪽의 점수 가중치 (2026-12-09)."""
from __future__ import annotations

import json

import pytest

from chatbot_demo_v2.ragcore.rag3 import doc_policy as dp

CONSULT = "WEISS-DE-001-(컨설팅)완료보고서-3.통합관제시스템-v0.82.pdf"
USAGE = "이용관리_20260702.pdf"
SUPER = "통합관제(최고관리자)_20260702.pdf"


@pytest.fixture(autouse=True)
def _on(monkeypatch):
    monkeypatch.setenv("DOC_POLICY_ENABLED", "true")


def test_기본값은_꺼짐(monkeypatch):
    monkeypatch.delenv("DOC_POLICY_ENABLED")
    assert not dp.enabled() and dp.weight_for("로그인", CONSULT, 50) == (1.0, "")


@pytest.fixture
def policy():
    return dp.load_policy()


def test_저장소_정책_파일이_읽힌다(policy):
    assert policy and policy["weights"] == {"background": 0.5, "provider": 0.5, "admin": 0.5}


@pytest.mark.parametrize("doc,page,w", [
    (CONSULT, 50, 0.5),            # 배경 문서
    (USAGE, 11, 1.0),              # 이용관리 1~34쪽: 학교
    (USAGE, 34, 1.0),
    (USAGE, 35, 0.5),              # 35~64쪽: 통신사업자
    (USAGE, 38, 0.5),
    (USAGE, 64, 0.5),
    (USAGE, 65, 0.5),              # 65~133쪽: 관리자
    (USAGE, 133, 0.5),
    (SUPER, 80, 0.5),              # 최고관리자 매뉴얼 전체
    ("★. 무선랜 구축운영 가이드라인_0.1v_20p수정_2023년.pdf", 22, 1.0),   # 정책에 없는 문서
    ("통합관제(사용자)_20260702.pdf", 53, 1.0),                         # 대상 확인 전이라 그대로
])
def test_일반_질문의_가중치(policy, doc, page, w):
    assert dp.weight_for("로그인이 안 돼요", doc, page, policy)[0] == w


@pytest.mark.parametrize("question,doc,page", [
    ("통합관제시스템 개선 방향은?", CONSULT, 50),
    ("현황 분석 결과 알려줘", CONSULT, 10),
    ("통신사업자로 로그인하는 방법", USAGE, 38),
    ("이용관리시스템 관리자 비밀번호 초기화", USAGE, 68),
    ("최고관리자 화면에서 AP 등록", SUPER, 80),
])
def test_질문이_대상을_가리키면_가중치_1(policy, question, doc, page):
    assert dp.weight_for(question, doc, page, policy)[0] == 1.0


def test_스위치로_끈다(policy, monkeypatch):
    monkeypatch.setenv("DOC_POLICY_ENABLED", "false")
    assert dp.weight_for("로그인", CONSULT, 50, policy) == (1.0, "")


def test_파일이_없거나_깨져도_검색은_계속된다(tmp_path, monkeypatch):
    monkeypatch.setenv("DOC_POLICY_PATH", str(tmp_path / "none.json"))
    assert dp.load_policy() is None and dp.weight_for("로그인", CONSULT, 50) == (1.0, "")
    bad = tmp_path / "bad.json"
    bad.write_text("{broken", encoding="utf-8")
    monkeypatch.setenv("DOC_POLICY_PATH", str(bad))
    assert dp.load_policy() is None


def test_파일을_고치면_다시_읽는다(tmp_path, monkeypatch):
    p = tmp_path / "p.json"
    p.write_text(json.dumps({"weights": {"background": 0.3}, "documents": {CONSULT: {"kind": "background"}}}),
                 encoding="utf-8")
    monkeypatch.setenv("DOC_POLICY_PATH", str(p))
    assert dp.weight_for("로그인", CONSULT, 1)[0] == 0.3
    p.write_text(json.dumps({"weights": {"background": 0.2}, "documents": {CONSULT: {"kind": "background"}}}),
                 encoding="utf-8")
    import os
    os.utime(p, ns=(1, 2 * 10 ** 18))            # 수정 시각을 확실히 바꾼다
    assert dp.weight_for("로그인", CONSULT, 1)[0] == 0.2


def test_검색_재정렬에_반영된다(monkeypatch):
    """retrieve._run_retrieval_reranked 가 가중치를 곱해 순위와 거절 기준을 정한다."""
    from types import SimpleNamespace

    from chatbot_demo_v2.ragcore.rag3 import retrieve as rt

    def chunk(doc, page, cid):
        return SimpleNamespace(text="t", metadata={"document_name": doc, "page_number": page,
                                                   "doc_slug": doc[:6], "chunk_id": cid})

    cands = [chunk(CONSULT, 50, "c1"), chunk(USAGE, 11, "c2")]
    scores = [0.12, 0.09]
    monkeypatch.setattr(rt, "get_flat_chunk_index",
                        lambda c, b: SimpleNamespace(query=lambda *a, **k: cands))
    monkeypatch.setattr(rt, "get_reranker", lambda c: SimpleNamespace(
        rank=lambda q, texts: [SimpleNamespace(index=i, score=s) for i, s in enumerate(scores)]))
    monkeypatch.setattr(rt, "get_metadata_matcher", lambda c: SimpleNamespace(
        compute_boost=lambda q, slug, s: SimpleNamespace(boost_score=0.0, reason="")))
    monkeypatch.setattr(rt, "fetch_pages", lambda c, ids: ({}, {}))
    monkeypatch.setattr(rt.metrics, "record_embed", lambda: None)
    monkeypatch.setattr(rt.metrics, "record_rerank", lambda: None)
    backend = SimpleNamespace(embed=lambda xs, is_query=False: [[0.0]])
    cfg = SimpleNamespace(retrieve_candidates=20, rerank_score_floor=0.05, final_pages=6,
                          rerank_use_raw_text=False, figure_area_ratio_threshold=0.5, scanned_table_verify=True)

    r = rt._run_retrieval_reranked("로그인이 안 돼요", cfg, backend)
    assert [p["page_number"] for p in r.selected_pages][:2] == [11, 50]      # 배경 0.12×0.5=0.06 < 0.09
    assert r.candidate_chunks[0]["chunk_id"] == "c2"
    cfg.rerank_score_floor = 0.1
    r = rt._run_retrieval_reranked("로그인이 안 돼요", cfg, backend)
    assert r.answer_path == "none"                                            # 0.09 / 0.06 모두 기준 미달
