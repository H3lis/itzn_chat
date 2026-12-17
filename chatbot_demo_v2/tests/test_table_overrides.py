# -*- coding: utf-8 -*-
"""쪽마다 지정한 경계로 표를 다시 읽는 보정(table_overrides) 테스트 (2026-12-18).

『23년 학교 유무선 운영·관리 안내서』 60쪽 '스쿨넷 접속 유형 구성' 표는 바깥 세로선이 없어 pdfplumber 가
셀을 놓쳤고, ① 칸의 둘째 줄이 ② 칸 뒤에 붙어 추출됐다.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from chatbot_demo_v2.ragcore.rag3.table_overrides import extract_with_override, override_spec

PKG = Path(__file__).resolve().parents[1]
SLUG = "23-b3bffb22"
PDF = PKG / "raw_data" / "documents" / "★23년 학교 유무선 운영·관리 안내서_최종.pdf"
MANIFEST = PKG / "ragdata" / "source_parsed" / SLUG / "manifest.json"

ROW1 = "① 방화벽+백본 스위치 접속: 인천, 경기, 대전, 강원, 전북, 광주, 경북, 전남, 대구, 울산, 경남, 부산, 제주, 세종"
ROW2 = "② 방화벽 접속: 서울, 충남, 충북"


def test_override_spec_lookup():
    assert override_spec(SLUG, 60)["title"] == "스쿨넷 접속 유형 구성"
    assert override_spec(SLUG, "60") is not None
    assert override_spec(SLUG, 59) is None
    assert override_spec("no-such-doc", 60) is None


@pytest.mark.skipif(not PDF.is_file(), reason="원본 PDF 없음")
def test_extract_p60_keeps_cells_apart():
    import pdfplumber

    with pdfplumber.open(str(PDF)) as pdf:
        text, table_md, bbox = extract_with_override(pdf.pages[59], override_spec(SLUG, 60))
    assert ROW1 in text and ROW2 in text
    assert "| 해당 교육청 | 인천, 경기, 대전, 강원, 전북, 광주, 경북, 전남, 대구, 울산, 경남, 부산, 제주, 세종 | 서울, 충남, 충북 |" in table_md
    # 칸이 섞인 원래 줄이 본문에 남지 않는다
    assert "서울, 충남, 충북\n교육청\n대구" not in text
    assert "Key Message" in text and "접속 유형은 교육청별로 상이함" in text  # 표 위·아래 글은 유지
    assert all(0.0 <= x <= 1.0 for x in bbox) and bbox[0] < bbox[2] and bbox[1] < bbox[3]


@pytest.mark.skipif(not MANIFEST.is_file(), reason="매니페스트 없음")
def test_patched_manifest_loads_from_source_parsed(tmp_path):
    """보정 표시 키가 PageRecord 필드가 아니면 로더가 조용히 다음 후보(옛 parsed_v25)로 넘어간다."""
    from chatbot_demo_v2.ragcore.rag3.ingest import _load_source_manifest

    class _Cfg:
        source_parsed = MANIFEST.parent.parent
        parsed_dir = tmp_path / "none1"
        cache_dir = tmp_path / "none2"

    # 다른 후보가 잡히지 않도록 source_parsed 의 형제 경로(parsed_v25)도 보지 않게 임시 복사본을 쓴다
    sp = tmp_path / "source_parsed" / SLUG
    sp.mkdir(parents=True)
    sp.joinpath("manifest.json").write_bytes(MANIFEST.read_bytes())
    _Cfg.source_parsed = tmp_path / "source_parsed"

    di = _load_source_manifest(_Cfg, SLUG)
    assert di is not None
    p60 = next(p for p in di.pages if p.page_number == 60)
    assert ROW2 in p60.text and p60.has_table and p60.page_type == "table"
    raw = json.loads(MANIFEST.read_text(encoding="utf-8"))
    rec = next(p for p in raw["pages"] if p["page_number"] == 60)
    assert rec.get("_table_override") is True and "table_override" not in rec
