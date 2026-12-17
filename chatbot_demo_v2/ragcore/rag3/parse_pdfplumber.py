"""pdfplumber+fitz 폴백 파서. MinerU가 없거나 실패했을 때만 쓰인다.

표를 셀 구조로 정확히 뽑지 못하는 한계(설계 문서의 "표 뭉갬" 문제)가 있고 스캔 문서는
텍스트를 거의 못 뽑는다 — 그래도 파이프라인이 완전히 죽는 것보다 낫다는 최후 폴백이다.
"""
from __future__ import annotations

import logging
from pathlib import Path

import fitz  # PyMuPDF
import pdfplumber

from .config import Config
from .imaging import crop_norm_bbox, save_jpeg
from .parse import DocumentInfo, PageRecord
from .table_overrides import extract_with_override, override_spec
from .utils import doc_slug

logger = logging.getLogger(__name__)

_SCANNED_TEXT_RATIO_THRESHOLD = 0.2


def _table_to_markdown(table: list[list[str | None]]) -> str:
    if not table or not table[0]:
        return ""
    rows = [[("" if c is None else str(c).replace("\n", " ")) for c in row] for row in table]
    header, body = rows[0], rows[1:]
    lines = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    for row in body:
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


def _table_lost_column(table: list[list[str | None]]) -> bool:
    """머리글에 이름이 있는데 본문 칸이 모두 빈 열이 있으면 추출 실패로 본다.

    2026-12-16(개선계획 4-1): 5단계 제공 가이드 p11 요금표에서 '제주특별자치도 교육청' 열이 통째로 비어
    추출됐다. 이 표가 본문에 함께 들어가 "요금이 공란"이라는 답이 나왔다. 이런 표는 버리고 본문 줄을 쓴다.
    """
    if not table or len(table) < 4:
        return False
    head, body = table[:2], table[2:]
    width = max(len(r) for r in table)
    for c in range(width):
        label = any((r[c] if c < len(r) else None) not in (None, "") for r in head)
        empty = all((r[c] if c < len(r) else None) in (None, "") for r in body)
        if label and empty:
            return True
    return False


def _is_two_up(pl_page) -> bool:
    """가로 한 장에 두 쪽이 나란히 인쇄된 페이지인지(가로형이고 좌우 반쪽에 각각 본문이 있음)."""
    w, h = pl_page.width, pl_page.height
    if w < h * 1.2:
        return False
    try:
        left = pl_page.crop((0, 0, w / 2, h)).extract_text() or ""
        right = pl_page.crop((w / 2, 0, w, h)).extract_text() or ""
    except Exception:
        return False
    return len(left.strip()) > 50 and len(right.strip()) > 50


def _extract_page(pl_page) -> tuple[str, list[str], tuple[float, float, float, float] | None, bool]:
    """페이지 본문·표 마크다운·첫 표의 정규화 bbox·2단 여부.

    2단(두 쪽 나란히) 페이지는 좌우 반쪽을 따로 읽는다. 통째로 읽으면 왼쪽 쪽과 오른쪽 쪽의 줄이
    한 줄씩 섞인다(5단계 제공 가이드 p16 SLA 표의 '30분 이내 통보'·'1시간 이내 복구'가 다른 줄과 섞였다).
    """
    pw, ph = pl_page.width, pl_page.height
    two_up = _is_two_up(pl_page)
    regions = [(0, 0, pw / 2, ph), (pw / 2, 0, pw, ph)] if two_up else [None]
    texts: list[str] = []
    tables_md: list[str] = []
    bbox_norm = None
    for box in regions:
        part = pl_page.crop(box) if box else pl_page
        texts.append(part.extract_text() or "")
        for t in part.find_tables():
            rows = t.extract()
            if _table_lost_column(rows):
                continue
            md = _table_to_markdown(rows)
            if md:
                tables_md.append(md)
                if bbox_norm is None:
                    x0, top, x1, bottom = t.bbox   # crop 해도 bbox 는 원래 페이지 좌표다
                    bbox_norm = (x0 / pw, top / ph, x1 / pw, bottom / ph)
    text = "\n\n".join(s for s in texts if s.strip())
    return text, tables_md, bbox_norm, two_up


def _classify_page(fitz_page: fitz.Page, text: str, has_table: bool) -> tuple[str, float]:
    has_text = len(text.strip()) > 50
    images = fitz_page.get_images()
    drawings = fitz_page.get_drawings()
    page_area = fitz_page.rect.width * fitz_page.rect.height or 1.0

    figure_area = 0.0
    for img in images:
        try:
            rects = fitz_page.get_image_rects(img[0])
            for r in rects:
                figure_area += r.width * r.height
        except Exception:
            continue
    figure_area_ratio = min(1.0, figure_area / page_area)

    if has_table:
        return "table", figure_area_ratio
    if not has_text and (images or len(drawings) > 10):
        return "figure", figure_area_ratio
    return "text", figure_area_ratio


def parse_pdf_pdfplumber(abs_path: Path, rel_path: str, config: Config) -> DocumentInfo:
    slug = doc_slug(rel_path)
    pages_out_dir = config.parsed_dir / slug / "pages"
    crops_out_dir = config.parsed_dir / slug / "table_crops"

    fitz_doc = fitz.open(str(abs_path))
    n_pages = len(fitz_doc)
    plumber_doc = pdfplumber.open(str(abs_path))

    pages: list[PageRecord] = []
    text_page_count = 0
    try:
        for i in range(n_pages):
            page_num = i + 1
            fitz_page = fitz_doc[i]

            text = ""
            tables_md: list[str] = []
            table_bbox_norm: tuple[float, float, float, float] | None = None
            two_up = False
            try:
                pl_page = plumber_doc.pages[i]
                text, tables_md, table_bbox_norm, two_up = _extract_page(pl_page)
            except Exception as e:
                logger.warning("%s p%d pdfplumber 추출 실패: %s", rel_path, page_num, e)
            spec = override_spec(slug, page_num)
            if spec:  # 셀 구조를 놓치는 표: 지정 경계로 다시 읽는다(table_overrides.py)
                try:
                    text, table_md, table_bbox_norm = extract_with_override(plumber_doc.pages[i], spec)
                    tables_md = [table_md]
                except Exception as e:  # noqa: BLE001
                    logger.warning("%s p%d 표 보정 실패(기본 추출 유지): %s", rel_path, page_num, e)

            if len(text.strip()) > 50:
                text_page_count += 1

            mat = fitz.Matrix(config.answer_image_dpi / 72, config.answer_image_dpi / 72)
            pix = fitz_page.get_pixmap(matrix=mat)
            pages_out_dir.mkdir(parents=True, exist_ok=True)
            page_image_path = pages_out_dir / f"p{page_num:04d}.png"
            if not page_image_path.exists():
                pix.save(str(page_image_path))

            has_table = bool(tables_md)
            page_type, figure_area_ratio = _classify_page(fitz_page, text, has_table)

            table_crop_path = ""
            if has_table and table_bbox_norm is not None:
                crop = crop_norm_bbox(page_image_path, *table_bbox_norm)
                crop_path = crops_out_dir / f"p{page_num:04d}_table.jpg"
                save_jpeg(crop, crop_path)
                table_crop_path = str(crop_path)

            table_markdown = "\n\n".join(tables_md)
            full_text = text
            if table_markdown:
                full_text = f"{text}\n\n{table_markdown}" if text else table_markdown

            pages.append(
                PageRecord(
                    document_name=Path(rel_path).name,
                    file_path=rel_path,
                    doc_slug=slug,
                    page_number=page_num,
                    page_type=page_type,
                    text=full_text,
                    is_scanned=False,  # 문서 전체 text_ratio 계산 후 아래서 일괄 갱신
                    has_table=has_table,
                    table_markdown=table_markdown,
                    table_crop_path=table_crop_path,
                    page_image_path=str(page_image_path),
                    figure_area_ratio=figure_area_ratio,
                    char_count=len(full_text.strip()),
                    two_up=two_up,
                )
            )
    finally:
        fitz_doc.close()
        plumber_doc.close()

    text_ratio = text_page_count / n_pages if n_pages else 0.0
    is_scanned = text_ratio < _SCANNED_TEXT_RATIO_THRESHOLD
    if is_scanned:
        for p in pages:
            p.is_scanned = True
        logger.warning(
            "%s: 스캔 문서로 판정(text_ratio=%.2f) — 이미지 OCR(Tesseract/EasyOCR) 추출을 시도합니다.",
            rel_path,
            text_ratio,
        )
        # 이미지 OCR 지원: 렌더링된 페이지 이미지 기반 OCR 텍스트 추출 시도
        try:
            from .converters import try_ocr_image_bytes
            ocr_success_count = 0
            for p in pages:
                if p.page_image_path and Path(p.page_image_path).is_file():
                    img_bytes = Path(p.page_image_path).read_bytes()
                    ocr_res = try_ocr_image_bytes(img_bytes)
                    if ocr_res:
                        p.text = (p.text + "\n\n### [OCR 추출 텍스트]\n" + ocr_res).strip()
                        p.char_count = len(p.text)
                        ocr_success_count += 1
            if ocr_success_count > 0:
                logger.info("%s: 스캔 페이지 %d개에 대해 이미지 OCR 텍스트 추출 성공", rel_path, ocr_success_count)
            else:
                logger.info("%s: 설치된 OCR 모듈(Tesseract/EasyOCR)이 없어 페이지만 렌더링됨", rel_path)
        except Exception as oe:
            logger.debug("%s: 스캔 페이지 OCR 시도 중 예외: %s", rel_path, oe)

    return DocumentInfo(
        document_name=Path(rel_path).name,
        rel_path=rel_path,
        abs_path=str(abs_path),
        doc_slug=slug,
        page_count=n_pages,
        parser_used="pdfplumber",
        pages=pages,
    )
