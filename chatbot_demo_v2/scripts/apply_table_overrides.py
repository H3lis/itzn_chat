# -*- coding: utf-8 -*-
"""table_overrides.py 에 등록한 쪽의 표를 다시 읽어 source_parsed 매니페스트에 반영한다 (2026-12-18).

전체 재파싱 없이 해당 쪽의 text·table_markdown·has_table·page_type·char_count·table_crop_path 만 바꾼다.
원본 매니페스트는 같은 폴더에 manifest.json.bak_<시각> 으로 백업한다(reparse_two_up_pages.py 와 같은 방식).

사용:
    python chatbot_demo_v2/scripts/apply_table_overrides.py 23-b3bffb22 [--dry-run]
그 다음 해당 문서만 증분 색인한다: 관리자 화면 '문서 색인'(강제 재파싱은 켜지 않아도 된다).
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

import pdfplumber

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT.parent))

from chatbot_demo_v2.ragcore.rag3.table_overrides import TABLE_OVERRIDES, extract_with_override  # noqa: E402


def apply(slug: str, *, dry_run: bool = False) -> list[int]:
    pages_spec = TABLE_OVERRIDES.get(slug) or {}
    if not pages_spec:
        print(f"{slug}: 등록된 보정 없음")
        return []
    man_path = ROOT / "ragdata" / "source_parsed" / slug / "manifest.json"
    man = json.loads(man_path.read_text(encoding="utf-8"))
    pdf_path = ROOT / "raw_data" / "documents" / man["rel_path"]
    if not pdf_path.is_file():
        raise FileNotFoundError(f"원본 PDF 없음: {pdf_path}")

    changed = []
    with pdfplumber.open(str(pdf_path)) as pdf:
        for rec in man["pages"]:
            pn = int(rec["page_number"])
            spec = pages_spec.get(pn)
            if not spec:
                continue
            text, table_md, bbox = extract_with_override(pdf.pages[pn - 1], spec)
            full = f"{text}\n\n{table_md}"
            before = rec.get("char_count")
            rec.update(text=full, table_markdown=table_md, has_table=True, page_type="table",
                       char_count=len(full.strip()), _table_override=True)
            img = Path(rec.get("page_image_path") or "")
            crop = Path(rec.get("table_crop_path") or "")
            if img.is_file() and crop.name and not dry_run:
                from chatbot_demo_v2.ragcore.rag3.imaging import crop_norm_bbox, save_jpeg
                save_jpeg(crop_norm_bbox(img, *bbox), crop)
            changed.append(pn)
            print(f"p{pn}: 글자수 {before} -> {rec['char_count']}")
    if dry_run or not changed:
        return changed
    bak = man_path.with_name(f"manifest.json.bak_{datetime.now():%Y%m%dT%H%M%S}")
    shutil.copy2(man_path, bak)
    man_path.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"저장: {man_path} (백업 {bak.name})")
    return changed


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    apply(args.slug, dry_run=args.dry_run)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
