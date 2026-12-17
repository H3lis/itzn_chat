"""pdfplumber 가 셀 구조를 놓치는 표를, 쪽마다 지정한 테두리 좌표로 다시 읽는다 (2026-12-18).

pdfplumber 는 바깥 세로선이 없는 표(왼쪽·오른쪽이 열린 표)를 머리글 한 줄짜리로 잘못 잡는다. 그러면 표는
버려지고 본문 텍스트만 남는데, 칸이 줄 단위로 섞여 어느 값이 어느 칸인지 알 수 없게 된다.

예: 『23년 학교 유무선 운영·관리 안내서』 60쪽 '스쿨넷 접속 유형 구성' 표. ① 방화벽+백본 스위치 접속 칸의
둘째 줄(대구, 울산, 경남, 부산, 제주, 세종)이 ② 방화벽 접속 칸(서울, 충남, 충북) 뒤에 붙어 추출됐다.
본시험 라벨을 만들 때 사람도 이 텍스트를 잘못 읽었다.

좌표(포인트)는 페이지의 가로 테두리선(얇은 사각형)과 칸 구분선에서 읽었다. 바깥 세로선이 없는 표는
본문 여백을 바깥 경계로 쓴다. 파서(parse_pdfplumber)와 매니페스트 보정 스크립트
(scripts/apply_table_overrides.py)가 같은 함수를 쓰므로, 강제 재파싱을 해도 보정이 유지된다.
"""
from __future__ import annotations

from typing import Any

#: {doc_slug: {page_number: spec}}
#:   v / h         : 표의 세로·가로 경계(포인트). 첫 행이 머리글이다.
#:   cell_replace  : {(행 머리 셀 텍스트, 공백 제거): 그 행의 내용 칸에 대신 쓸 문장}. 그림이라 글자가
#:                   뒤섞여 나오는 칸을 그림 설명으로 바꾼다.
#:   title         : 표 제목(선형화 문장 앞에 붙인다).
TABLE_OVERRIDES: dict[str, dict[int, dict[str, Any]]] = {
    "23-b3bffb22": {
        60: {
            "title": "스쿨넷 접속 유형 구성",
            "v": [37.0, 81.3, 279.4, 479.0],
            "h": [227.0, 270.5, 330.8, 496.0, 553.6],
            "cell_replace": {
                "구성개념": [
                    "(구성도 그림) 스쿨넷 인터넷 → 방화벽 → 백본스위치(보안스위치, L3스위치 등) → "
                    "업무망 L2스위치·교육망 L2스위치·무선망 L2PoE스위치 → 무선AP",
                    "(구성도 그림) 스쿨넷 인터넷 → 방화벽 → 업무망 백본스위치·교육망 백본스위치·"
                    "무선망 L2PoE스위치 → 무선AP",
                ],
            },
        },
    },
}


def _clean(cell: str | None) -> str:
    return " ".join(str(cell or "").split())


def _key(cell: str | None) -> str:
    return "".join(str(cell or "").split())


def override_spec(slug: str, page_number: int) -> dict[str, Any] | None:
    return (TABLE_OVERRIDES.get(slug) or {}).get(int(page_number))


def extract_with_override(pl_page, spec: dict[str, Any]) -> tuple[str, str, tuple[float, float, float, float]]:
    """지정 경계로 표를 읽어 (본문, 표 마크다운, 정규화 bbox)를 돌려준다.

    본문 = 표 위쪽 글 + 표를 행 단위로 풀어 쓴 문장 + 표 아래쪽 글. 표 안의 글은 본문에 다시 넣지 않는다
    (칸이 섞인 줄이 남으면 보정한 의미가 없다).
    """
    v, h = list(spec["v"]), list(spec["h"])
    pw, ph = pl_page.width, pl_page.height
    rows = pl_page.extract_tables({
        "vertical_strategy": "explicit", "horizontal_strategy": "explicit",
        "explicit_vertical_lines": v, "explicit_horizontal_lines": h, "text_x_tolerance": 1.5,
    })
    if not rows or len(rows[0]) < 2:
        raise ValueError("지정한 경계로 표를 읽지 못했다")
    table = [[_clean(c) for c in r] for r in rows[0]]
    repl = spec.get("cell_replace") or {}
    for r in table[1:]:
        new = repl.get(_key(r[0]))
        if new:
            r[1:] = list(new)[: len(r) - 1]

    header, body = table[0], table[1:]
    md = ["| " + " | ".join(header) + " |", "| " + " | ".join("---" for _ in header) + " |"]
    md += ["| " + " | ".join(r) + " |" for r in body]
    table_md = "\n".join(md)

    title = spec.get("title") or ""
    lines = [f"[{title}]" if title else "[표]"]
    for r in body:
        cells = "; ".join(f"{header[i]}: {r[i]}" for i in range(1, len(r)) if r[i])
        lines.append(f"{r[0]} — {cells}")
    linear = "\n".join(lines)

    above = (pl_page.crop((0, 0, pw, h[0])).extract_text() or "").strip()
    below = (pl_page.crop((0, h[-1], pw, ph)).extract_text() or "").strip()
    text = "\n\n".join(s for s in (above, linear, below) if s)
    bbox_norm = (v[0] / pw, h[0] / ph, v[-1] / pw, h[-1] / ph)
    return text, table_md, bbox_norm
