# -*- coding: utf-8 -*-
"""개선계획 4-1: 2단(두 쪽 나란히) 페이지 재색인 (2026-12-16).

- 열이 통째로 빈 표(추출 실패)는 버린다.
- two_up 페이지는 왼쪽 쪽·오른쪽 쪽·표 단위로 청크를 나눈다(리랭커가 청크 앞부분만 보므로).
- two_up 표시가 없는 기존 페이지 청킹은 그대로다.
- 관리자 단일 문서 색인도 카탈로그를 써서 청크 접두어를 유지한다.
"""
from __future__ import annotations

from types import SimpleNamespace

from chatbot_demo_v2.ragcore.rag3.ingest import collect_chunk_records
from chatbot_demo_v2.ragcore.rag3.parse import DocumentInfo, PageRecord
from chatbot_demo_v2.ragcore.rag3.parse_pdfplumber import _table_lost_column


def test_table_with_empty_labelled_column_is_dropped():
    lost = [["구분", "100km", "제주"], ["", "", ""], ["100M", "1,818,000", None],
            ["200M", "2,181,000", ""]]
    ok = [["구분", "100km", "제주"], ["", "", ""], ["100M", "1,818,000", "2,907,000"],
          ["200M", "2,181,000", ""]]
    assert _table_lost_column(lost) is True
    assert _table_lost_column(ok) is False
    assert _table_lost_column(lost[:3]) is False  # 행이 적으면 판단하지 않는다


def _page(text: str, *, two_up: bool, has_table: bool = True) -> PageRecord:
    return PageRecord(
        document_name="doc.pdf", file_path="doc.pdf", doc_slug="d", page_number=3,
        page_type="table" if has_table else "text", text=text, is_scanned=False,
        has_table=has_table, table_markdown="", table_crop_path="", page_image_path="",
        figure_area_ratio=0.0, char_count=len(text), two_up=two_up,
    )


def _chunks(page: PageRecord, monkeypatch):
    import chatbot_demo_v2.ragcore.rag3.ingest as ingest
    monkeypatch.setattr(ingest, "_load_content_list", lambda config, slug: None)
    config = SimpleNamespace(chunk_target_chars=700, chunk_min_chars=40)
    doc = DocumentInfo(document_name="doc.pdf", rel_path="doc.pdf", abs_path="", doc_slug="d",
                       page_count=1, parser_used="pdfplumber", pages=[page])
    ids, texts, metas, counts = collect_chunk_records(config, {"d": "문서: doc.pdf"}, "d", doc)
    return ids, texts, metas, counts


LEFT = "왼쪽 쪽 요금표\n100M 1,818,000 2,181,000 2,907,000"
RIGHT = "오른쪽 쪽 SLA\n장애 발생 시점 기준 30분 이내 통보"
TABLE = "| 구분 | 요금 |\n| --- | --- |\n| 100M | 1,818,000 |"


def test_two_up_page_splits_halves_and_tables(monkeypatch):
    ids, texts, metas, counts = _chunks(_page(f"{LEFT}\n\n{RIGHT}\n\n{TABLE}", two_up=True), monkeypatch)
    assert ids == ["d_p0003_c01", "d_p0003_c02", "d_p0003_c03"]
    assert "2,907,000" in texts[0] and "30분" not in texts[0]
    assert texts[1].startswith("문서: doc.pdf | p3\n오른쪽 쪽 SLA")
    assert [m["block_type"] for m in metas] == ["text", "text", "table"]
    assert counts == {"text": 2, "table": 1}


def test_long_half_is_packed_to_target(monkeypatch):
    half = "\n".join(f"{i}행 " + "가" * 95 for i in range(20))  # 약 2,000자
    ids, texts, _, _ = _chunks(_page(f"{half}\n\n{RIGHT}", two_up=True, has_table=False), monkeypatch)
    assert len(ids) >= 4
    assert all(len(t.split("\n", 1)[1]) <= 800 for t in texts)


def test_page_without_two_up_keeps_single_table_chunk(monkeypatch):
    ids, texts, metas, _ = _chunks(_page(f"{LEFT}\n\n{RIGHT}\n\n{TABLE}", two_up=False), monkeypatch)
    assert ids == ["d_p0003_c01"]
    assert metas[0]["block_type"] == "table"


def test_old_manifest_without_two_up_loads():
    rec = PageRecord(document_name="a", file_path="a", doc_slug="a", page_number=1, page_type="text",
                     text="x", is_scanned=False, has_table=False, table_markdown="",
                     table_crop_path="", page_image_path="", figure_area_ratio=0.0)
    assert rec.two_up is False


def test_admin_single_doc_index_uses_catalog():
    from chatbot_demo_v2.app.admin_service import DocumentManager
    from chatbot_demo_v2.config.settings import load_settings

    settings = load_settings()
    mgr = DocumentManager.__new__(DocumentManager)
    mgr.settings = settings
    mgr.docs_dir = settings.raw_data_dir / "documents"
    cfg = mgr._get_rag_config()
    if settings.raw_catalog_path.is_file():
        assert cfg.catalog_excel_path.resolve() == settings.raw_catalog_path.resolve()
