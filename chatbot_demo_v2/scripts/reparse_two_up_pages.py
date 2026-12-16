# -*- coding: utf-8 -*-
"""2단(가로 한 장에 두 쪽) 페이지의 본문·표를 좌우로 나눠 다시 추출해 source_parsed 매니페스트에 반영한다.

개선계획 4-1 (2026-12-16). 전체 재파싱(MinerU) 없이, 이미 있는 매니페스트에서 2단 페이지의
text·table_markdown·has_table·page_type·char_count 만 바꾼다. 페이지 이미지·번호는 그대로다.
원본 매니페스트는 같은 폴더에 manifest.json.bak_<시각> 으로 백업한다.

사용:
    python chatbot_demo_v2/scripts/reparse_two_up_pages.py 5-c9ff266c [--dry-run]
그 다음 해당 문서만 증분 색인: 관리자 화면 '문서 색인'(DocumentManager.index_single_document).
카탈로그(raw_data/catalog)를 함께 써야 청크 앞 분류·키워드 접두어가 유지된다.
2단 페이지에는 two_up=true 를 남겨, 청킹이 왼쪽 쪽·오른쪽 쪽·표 단위로 나누게 한다.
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

from chatbot_demo_v2.ragcore.rag3.parse_pdfplumber import _extract_page, _is_two_up  # noqa: E402


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    man_path = ROOT / "ragdata" / "source_parsed" / args.slug / "manifest.json"
    man = json.loads(man_path.read_text(encoding="utf-8"))
    pdf_path = ROOT / "raw_data" / "documents" / man["rel_path"]
    if not pdf_path.is_file():
        print(f"원본 PDF 없음: {pdf_path}")
        return 1

    changed = []
    with pdfplumber.open(str(pdf_path)) as pdf:
        for rec in man["pages"]:
            pl_page = pdf.pages[int(rec["page_number"]) - 1]
            if not _is_two_up(pl_page):
                continue
            text, tables_md, _, _ = _extract_page(pl_page)
            table_md = "\n\n".join(tables_md)
            full = f"{text}\n\n{table_md}" if table_md else text
            before = (rec.get("char_count"), rec.get("has_table"))
            rec["text"] = full
            rec["table_markdown"] = table_md
            rec["has_table"] = bool(tables_md)
            if rec.get("page_type") == "table" and not tables_md:
                rec["page_type"] = "text"
            elif tables_md and rec.get("page_type") == "text":
                rec["page_type"] = "table"
            if not tables_md:
                rec["table_crop_path"] = ""
            rec["char_count"] = len(full.strip())
            rec["two_up"] = True
            changed.append((rec["page_number"], before, (rec["char_count"], rec["has_table"])))

    for pn, b, a in changed:
        print(f"p{pn}: (글자수, 표) {b} -> {a}")
    print(f"2단 페이지 {len(changed)}개")
    if args.dry_run or not changed:
        return 0
    bak = man_path.with_name(f"manifest.json.bak_{datetime.now():%Y%m%dT%H%M%S}")
    shutil.copy2(man_path, bak)
    man_path.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"저장: {man_path} (백업 {bak.name})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
