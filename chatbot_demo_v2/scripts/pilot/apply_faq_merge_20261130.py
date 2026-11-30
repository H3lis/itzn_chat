# -*- coding: utf-8 -*-
"""중복 FAQ 통합 적용 (2026-11-30, 테스트결과_Claude/stage2/FAQ_통합안.md 확정본).

관리자 화면과 같은 FaqManager.update_faq / delete_faq 를 쓴다.
- 대표 FAQ: 답변·출처(·분류) 갱신. 질문은 바꾸지 않으므로 임베딩 재계산 불필요.
- 흡수 FAQ: 삭제 + faq_embeddings.json 에서 제거.
- 흡수 FAQ 의 질문은 대표 FAQ 의 유사 질문(aliases)으로 남긴다. 임베딩은 흡수 FAQ 의 기존 벡터를
  대표 ID 로 다시 붙인다(질문 문장이 같으므로 재계산 불필요). --no-aliases 로 끌 수 있다.
- 다른 FAQ 의 ID 는 바뀌지 않는다.

--dry-run 이면 바뀔 내용만 출력한다. 같은 내용을 두 번 적용해도 결과가 같다(흡수 ID 가 이미 없으면 건너뜀).
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from chatbot_demo_v2.app.faq_service import FaqManager  # noqa: E402

DATA = ROOT / "chatbot_demo_v2" / "data"

# (대표 ID, 흡수 ID 목록, 갱신 payload)
MERGES: list[tuple[str, list[str], dict]] = [
    ("무선망:14", ["학내망:3", "스쿨넷:16"], {"answer": (
        "교실 한두 곳이 아니라 학교 전체가 동시에 안 되면 개별 PC나 AP 문제가 아니라, 학교로 들어오는 인터넷 회선(스쿨넷)이나 "
        "방화벽·상단 스위치 같은 핵심 장비 쪽 장애일 가능성이 커요. 상단 장비 하나가 멈추면 그 아래 여러 교실이 한꺼번에 끊길 수 있어요. "
        "이 구간은 선생님이 직접 해결하기 어려우니 빠르게 알리는 게 중요해요.\n"
        "① 정보부(전산) 담당 선생님께 '학교 전체 인터넷 불통'을 바로 알려주세요.\n"
        "② 교육청(교육(연구정보)원)이나 유지보수 업체에 상황을 설명하고 점검을 요청하세요.\n"
        "③ 회선 장애로 확인되면 스쿨넷 사업자(통신사)에 고장신고를 해요.\n"
        "빠른 접수가 복구를 앞당겨요.")}),
    ("학내망:11", ["무선망:22"], {"answer": (
        "그 시간에 학교 전체 사용이 몰리거나 누군가 대용량 파일을 받는 등 회선에 부하가 걸렸을 가능성이 커요. "
        "교실 AP 문제가 아니라 학교로 들어오는 회선 용량 문제일 수도 있어요.\n"
        "점검은 ① 스위치 재시작 ② 기기 한 대만 연결해 속도 측정 순으로 해요. 한 대만 연결했을 때 정상이면 트래픽이 몰린 것이고, "
        "특정 PC의 바이러스 감염도 의심해 볼 수 있어요.\n"
        "반복되면 시간대와 증상, 속도 측정 결과를 기록해 전산 담당 선생님이나 유지보수 업체에 전달하세요. "
        "그래도 해결되지 않으면 스쿨넷 사업자에게 현재 회선 용량이 적정한지 점검을 요청하시면 돼요.")}),
    ("학내망:26", ["무선망:72"], {"answer": (
        "IP는 네트워크에서 기기마다 갖는 '주소'인데, 두 기기가 같은 주소를 쓰면 충돌이 나요. "
        "보통 누군가 IP를 임의로 바꿔 넣어 같은 고정 IP를 쓰는 기기가 생겼거나, 자동으로 주소를 나눠 주는 범위(DHCP 범위)가 겹치게 설정됐을 때 생겨요. "
        "학교 유선망 IP는 교육(연구정보)원이 정한 사설 IP 체계에 맞춰 부여하게 되어 있어, 임의로 바꾸면 충돌이 날 수 있어요. "
        "우선 PC를 재부팅해 보고, 그래도 같은 메시지가 뜨면 IP를 함부로 바꾸지 마시고 전산 담당 선생님께 점검을 요청하세요.")}),
    ("유무선통합관제:25", ["학내망:20"], {"fault_type": "장비 이해", "answer": (
        "학교 네트워크는 용도별로 길을 나눠 써요. 업무망(교사망)은 교무실·행정실 등 선생님 업무용, "
        "교육망(학생망)은 컴퓨터실·실습실 등 학생 컴퓨터용, 무선망은 수업용 태블릿·노트북의 와이파이용이에요. "
        "시험문제 같은 중요 자료 보안을 위해 이렇게 망을 나누는 것을 '망분리'라고 해요. "
        "그래서 교무실 PC와 학생용 와이파이는 사실상 다른 길을 써요. "
        "어느 망에서 문제가 생겼는지 알면 장애 위치를 좁히는 데 도움이 돼요. "
        "트래픽 대시보드에서 이 세 가지 망을 각각 IN/OUT 트래픽과 최번시(가장 혼잡한 시간대) 빈도"
        "(90%/70%/50% 이상 발생 건수)로 5분마다 갱신해 보여줘요.")}),
    ("무선망:2", ["학내망:13"], {"answer": (
        "당황하지 마시고 교실 천장이나 벽에 달린 작은 흰색 무선 공유기(AP)의 불빛(LED)부터 봐주세요. 불 상태에 따라 점검 방향이 달라져요.\n"
        "- 불이 아예 꺼져 있으면: AP에 연결된 랜선이 빠졌거나, 전원을 주는 PoE 스위치 쪽 문제일 수 있어요.\n"
        "- 빨간불이거나, 불은 들어와 있는데 와이파이 이름이 안 보이면: AP가 멈춘 것일 수 있으니 AP 재시작을 시도하거나 요청하세요.\n"
        "- 불이 정상인데 연결만 안 되면: 단말기(태블릿/노트북)나 비밀번호 문제일 가능성이 커요.\n"
        "그래도 안 되면 교육(연구정보)원이나 유지보수 업체에 장애 접수를 하시면 돼요.")}),
    ("무선망:7", ["무선망:40", "학내망:15"], {"answer": (
        "먼저 기기에 저장된 학교 와이파이를 '삭제(네트워크 삭제)'한 뒤 비밀번호를 처음부터 다시 입력해 보세요. "
        "예전 설정이 남아 있으면 계속 실패할 수 있어요.\n"
        "- '비밀번호가 틀렸다'고 나오면: 학교 무선망은 보통 WPA2 이상 보안이라 대소문자나 숫자 0과 영문 O를 헷갈리면 계속 실패해요. "
        "비밀번호가 최근에 바뀌었을 수도 있어요.\n"
        "- '연결할 수 없음'이 뜨거나 연결이 안 붙으면: 단말기가 AP로부터 인터넷 주소(IP)를 제대로 못 받아오는 경우가 많아요(IP 충돌 포함). "
        "와이파이를 껐다 켜거나 단말기를 재부팅해 보세요.\n"
        "그래도 안 되면 학교 담당 선생님께 현재 비밀번호를 확인하시고, 해결이 안 되면 유지보수 업체나 교육청에 문의하시면 돼요.\n\n"
        "💡 참고로 교육청이 일괄 지원하는 무선망(SmartClass, wi_pen_class 등)은 학교 자체 와이파이와 비밀번호가 다를 수 있어요.")}),
    ("무선망:8", ["무선망:39"], {}),  # 답변 유지, 출처만 합침
    ("스쿨넷:40", ["유무선통합관제:6"], {"answer": "__FROM__유무선통합관제:6"}),  # 흡수 FAQ 답변으로 교체
    ("스쿨넷:39", ["스쿨넷:2"], {"answer": (
        "스쿨넷(스쿨넷서비스)은 학교와 교육기관에 인터넷을 제공하는 통신 서비스예요. "
        "쉽게 말해 학교 건물 밖에서 교육청을 거쳐 학교까지 들어오는 '인터넷 회선' 자체라고 보시면 돼요. "
        "교실 천장의 와이파이(AP)는 그 인터넷을 교실 안에서 무선으로 뿌려주는 장비이고, 스쿨넷은 그 앞단의 인터넷 길이에요. "
        "그래서 와이파이 장비가 멀쩡해도 스쿨넷 회선에 문제가 생기면 인터넷이 안 될 수 있어요.")}),
    ("무선망:3", ["무선망:50"], {"answer": (
        "전원이 안 들어온 상태예요. 학교 AP는 콘센트가 아니라 천장에서 내려오는 랜선(UTP 케이블) 하나로 전원과 인터넷을 같이 받아요(PoE). "
        "그래서 그 랜선이 AP 뒷면에 제대로 꽂혀 있는지, 헐겁지 않은지 손으로 한 번 확인해 주세요. "
        "케이블을 뽑았다 다시 꽂아도 불이 안 들어오면 AP나 케이블 고장, 또는 전원을 보내 주는 PoE 스위치 해당 포트의 문제일 수 있어요. "
        "유지보수 업체나 교육청에 연락해 점검을 요청하시면 돼요.")}),
    ("무선망:83", ["학내망:32"], {"answer": (
        "아래 내용을 정리해 전달하면 처리가 훨씬 빨라져요.\n"
        "① 위치: 몇 학년 몇 반, 교무실 등 구체적으로\n"
        "② 대상: 유선 PC인지 와이파이인지, 기기 종류, 장비 번호(AP에 붙은 라벨의 AP 번호)\n"
        "③ 증상: 아예 안 됨 / 끊김 / 느림 / 특정 사이트만 안 됨 등\n"
        "④ 범위: 나만 그런지, 그 교실 전체인지, 학교 전체인지\n"
        "특히 '나만인지 전체인지'는 원인을 가르는 핵심 정보예요. 화면에 뜬 오류 메시지가 있으면 사진을 찍어두면 더 좋아요.")}),
    ("학내망:16", ["무선망:13"], {"answer": (
        "특정 교실만 안 되면 그 교실 AP나 그 교실로 가는 랜선·포트 문제일 가능성이 커요. "
        "무선AP는 교실마다 한 대씩 교실 안에 설치하게 되어 있으니, 우리 교실 AP의 불빛(전원/인터넷) 상태를 먼저 확인하세요. "
        "불이 꺼져 있으면 AP에 전원을 주는 PoE 스위치 포트나 랜선 문제예요. 불은 들어와 있는데 안 되면 AP를 재시작해 보세요. "
        "그래도 안 되면 AP 고장이나 케이블 문제일 수 있으니, 교실 번호와 함께 전산 담당 선생님이나 유지보수 업체에 알리면 점검이 빨라져요.")}),
]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--data-dir", default=str(DATA))
    ap.add_argument("--no-aliases", action="store_true", help="흡수 질문을 유사 질문으로 남기지 않는다")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")

    data_dir = Path(args.data_dir)
    mgr = FaqManager(SimpleNamespace(faq_path=data_dir / "faq.json", data_dir=data_dir))
    by_id = {e["id"]: e for e in mgr._read_data()["entries"]}

    changes = []
    for rep, absorbed, payload in MERGES:
        if rep not in by_id:
            raise SystemExit(f"대표 FAQ 없음: {rep}")
        live = [a for a in absorbed if a in by_id]
        if not live:
            print(f"[skip] {rep}: 흡수 대상이 이미 없음(적용됨)")
            continue
        p = dict(payload)
        if p.get("answer", "").startswith("__FROM__"):
            p["answer"] = by_id[p["answer"][len("__FROM__"):]]["answer"]
        sources = list(by_id[rep].get("source_files") or [])
        for a in live:
            for s in by_id[a].get("source_files") or []:
                if s not in sources:
                    sources.append(s)
        p["source_files"] = sources
        changes.append((rep, live, p))
        print(f"[{rep}] ← {', '.join(live)} | 바뀌는 필드: {', '.join(sorted(p))}")

    if args.dry_run:
        print(f"dry-run: 대표 {len(changes)}건 갱신, 흡수 {sum(len(c[1]) for c in changes)}건 삭제 예정")
        return 0

    emb_path = data_dir / "faq_embeddings.json"
    emb_before = json.loads(emb_path.read_text(encoding="utf-8"))
    emb_index = {fid: i for i, fid in reversed(list(enumerate(emb_before["ids"])))}  # 첫 행(대표 질문)

    alias_plan: dict[str, list[dict]] = {}
    for rep, live, _ in changes:
        for a in live:
            i = emb_index[a]
            alias_plan.setdefault(rep, []).append({
                "question": by_id[a]["question"],
                "question_normalized": by_id[a]["question_normalized"],
                "merged_from": a,
                "_vec": emb_before["vectors"][i],
                "_emb_q": emb_before["questions"][i],
            })

    for rep, live, p in changes:
        mgr.update_faq(rep, p)
        for a in live:
            assert mgr.delete_faq(a), a

    if not args.no_aliases:
        data = json.loads((data_dir / "faq.json").read_text(encoding="utf-8"))
        emb = json.loads(emb_path.read_text(encoding="utf-8"))
        has_norm = isinstance(emb.get("normalized"), list) and len(emb["normalized"]) == len(emb["ids"])
        for e in data["entries"]:
            for al in alias_plan.get(e["id"], []):
                aliases = e.setdefault("aliases", [])
                if any(x.get("merged_from") == al["merged_from"] for x in aliases):
                    continue
                aliases.append({k: v for k, v in al.items() if not k.startswith("_")})
                emb["ids"].append(e["id"])
                emb["questions"].append(al["_emb_q"])
                emb["vectors"].append(al["_vec"])
                if has_norm:
                    emb["normalized"].append(al["question_normalized"])
        emb["count"] = len(emb["ids"])
        tmp = data_dir / "faq.json.tmp"
        tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        tmp.replace(data_dir / "faq.json")
        emb_path.write_text(json.dumps(emb, ensure_ascii=False), encoding="utf-8")

    after = mgr._read_data()
    emb = json.loads((data_dir / "faq_embeddings.json").read_text(encoding="utf-8"))
    n_alias = sum(len(e.get("aliases") or []) for e in after["entries"])
    print(f"완료: FAQ {after['entry_count']}건(유사 질문 {n_alias}건), 임베딩 {len(emb['ids'])}행, "
          f"per_sheet={after['per_sheet']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
