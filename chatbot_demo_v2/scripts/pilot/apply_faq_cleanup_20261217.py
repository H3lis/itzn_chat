# -*- coding: utf-8 -*-
"""7단계 재시험에서 나온 되묻기 후보 문제를 FAQ 쪽에서 정리한다 (2026-12-17).

테스트결과_Claude/stage2/FAQ_후보정리/FAQ_후보정리_결과.md 참고. 관리자 화면과 같은 FaqManager 를 쓴다.

1. 학내망:29 질문을 'PC·기기 IP'로 좁힌다. 옛 질문은 "와이파이 설정을 바꾸고 싶어요"(0.950)와
   "새 AP를 설치하고 싶어"(0.436)에 엉뚱하게 걸렸다. 옛 질문은 별칭으로 남기지 않는다(남기면 같은 문제가 남는다).
   답변은 그대로다.
2. 유무선통합관제:23 질문을 답변 내용(통합관제 트래픽 대시보드의 '유선청약속도')에 맞춘다. 옛 질문 "우리 학교 인터넷
   속도(청약속도)가 얼마인지"는 "속도를 직접 재보는 방법"(학내망:12, 0.984)보다 높게(0.996) 걸렸다. '회선 계약 속도'로
   바꾸는 안은 회선 신청 상태(유무선통합관제:37)와 0.999로 겹쳐 버렸다. 답변은 그대로다.
3. 무선 AP 신규 설치·증설 FAQ를 무선망:86 으로 추가한다. 이전에는 이 질문을 받을 FAQ가 없었다. '교실에 무선 AP를…'
   문구는 "와이파이 설정을 바꾸고 싶어요"와 0.950으로 겹쳐 '학교에 AP(무선 공유기)를…'(0.330, 되묻기 하한 0.35 미만)로 정했다.
   '증설' 표현은 별칭으로 둔다(와이파이 설정과 0.000).
   근거: 무선망:29(구축 주체), 학내망:29(IP 할당), 무선망:56(PoE), 통합관제(사용자) 매뉴얼 51~53쪽(AP관리 '추가'·엑셀업로드).

질문 문장이 바뀌므로 실행 뒤 build_faq_embeddings.py 로 임베딩을 다시 만든다(--no-embed 로 생략 가능).
같은 내용을 두 번 적용해도 결과가 같다. --dry-run 이면 바뀔 내용만 출력한다.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from chatbot_demo_v2.app.faq_service import FaqManager  # noqa: E402
from chatbot_demo_v2.scenario.matcher import normalize_text  # noqa: E402

DATA = ROOT / "chatbot_demo_v2" / "data"

QUESTION_UPDATES = {
    "학내망:29": "교실 PC나 기기에 쓸 IP 주소를 새로 받고 싶은데, 제가 임의로 정해도 되나요?",
    "유무선통합관제:23": "통합관제 화면에서 우리 학교 청약속도는 어디서 보나요?",
}

NEW_AP_FAQ = {
    "id": "무선망:86",
    "sheet": "무선망",
    "question_type": "일반질문",
    "fault_type": "장비 이해",
    "question": "학교에 AP(무선 공유기)를 새로 설치하거나 추가하려면 어떻게 해야 하나요?",
    "answer": (
        "AP를 새로 달거나 늘리는 일은 학교 혼자 정하기보다 교육청과 함께 진행해요. 학교 무선망은 보통 교육부·교육청 주관 사업으로 "
        "구축되고(교육청 중심으로 짓거나 학교가 자체 구축), 설치 뒤의 관리도 그 체계를 따르기 때문이에요.\n"
        "① 정보부(전산) 담당 선생님을 통해 교육청(교육(연구정보)원)에 필요한 교실과 대수를 문의하세요.\n"
        "② AP에 쓸 IP는 교육(연구정보)원이 학교에 할당한 대역 안에서 정해진 범위로만 줘야 해요. 임의로 정하면 다른 기기와 충돌해요.\n"
        "③ AP는 PoE 스위치 포트에 연결해 랜선 하나로 전원과 데이터를 함께 받아요. 일반 스위치에 연결하면 별도의 PoE 인젝터가 필요해요.\n"
        "④ 설치한 AP는 학교 유무선 통합 플랫폼(WEISS)의 무선 > AP관리 화면에서 '추가'로 등록해요(MAC, AP명, IP, 설치장소 등). "
        "여러 대는 '엑셀업로드'로 한 번에 등록할 수 있어요. 등록 권한은 계정마다 다르니 담당자에게 확인하세요."
    ),
    "source_files": ["무선랜 구축운영 가이드라인.pdf", "학내전산망 설치 기준(2023.6)", "★05__FAQ.docx",
                     "통합관제(사용자)_20260702.pdf"],
}


NEW_AP_ALIASES = ["AP를 새로 설치하거나 증설하려면 어떻게 해야 하나요?"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--data-dir", default=str(DATA))
    ap.add_argument("--no-embed", action="store_true", help="임베딩 재생성을 건너뛴다")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    data_dir = Path(args.data_dir)
    mgr = FaqManager(SimpleNamespace(faq_path=data_dir / "faq.json", data_dir=data_dir))
    entries = mgr._read_data()["entries"]
    by_id = {e["id"]: e for e in entries}
    changed = False

    for fid, q in QUESTION_UPDATES.items():
        if fid not in by_id:
            raise SystemExit(f"FAQ 없음: {fid}")
        if by_id[fid]["question"] == q:
            print(f"[skip] {fid}: 이미 적용됨")
            continue
        print(f"[update] {fid}: {by_id[fid]['question']} -> {q}")
        if not args.dry_run:
            mgr.update_faq(fid, {"question": q})
        changed = True

    same = [e for e in entries if e["question"] == NEW_AP_FAQ["question"]]
    if same:
        print(f"[skip] 새 AP 설치 FAQ: 이미 있음 ({same[0]['id']})")
    else:
        print(f"[add] {NEW_AP_FAQ['sheet']}: {NEW_AP_FAQ['question']}")
        if not args.dry_run:
            new = mgr.create_faq(dict(NEW_AP_FAQ))
            print(f"      → ID {new['id']}")
            data = mgr._read_data()
            for e in data["entries"]:
                if e["id"] == new["id"]:
                    e["aliases"] = [{"question": q, "question_normalized": normalize_text(q)} for q in NEW_AP_ALIASES]
            mgr._write_data(data)
        changed = True

    if changed and not args.dry_run and not args.no_embed:
        print("임베딩 재생성: build_faq_embeddings.py")
        out = data_dir / "faq_embeddings.json"
        subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "chatbot_demo_v2/scripts/build_faq_embeddings.py"),
                        "--out", str(out)], check=True, env={**__import__("os").environ, "DEMO_DATA_DIR": str(data_dir)})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
