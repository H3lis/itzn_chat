"""본시험 집계: auto_scores.json + results_*.jsonl 을 받아 그룹별 지표와 DS-5 상세 판정을 만든다.

사용(저장소 루트):
    python analyze_main.py 이름=raw폴더:라벨 [이름=raw폴더:라벨 ...] > 집계.md
예: python analyze_main.py 되묻기ON=테스트결과_Claude/본시험/raw_되묻기ON:on

DS-5A 수치 판정은 자동 보조 판정이다.
- 수치 포함: numeric_claims 의 accepted_forms 중 하나가 답변 본문에 있으면 포함으로 센다(공백 무시).
- 근거 적중: evidence_any 의 (document_id, page_number)가 검색 상위 3개(rank ≤ 3) 안에 있으면 Page_Hit@3.
- 인용 적중: 답변의 citations 에 해당 쪽이 있는지.
방향·조건 오답(예: '이상'과 '초과')은 이 스크립트가 잡지 못하므로 보고서에서 사람이 따로 검토한다.
"""
from __future__ import annotations

import json
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

HARD = ("route_ok", "type_ok", "faq_ok", "scenario_ok", "position_ok", "clarify_required_ok")
SOFT = ("followup_ok", "areas_ok", "clarify_pool_ok")
ABSTAIN_WORDS = ("찾지 못", "확인되지 않", "포함되어 있지 않", "답변드리기 어렵", "제공하기 어렵", "범위를 벗어", "관련 정보가 없", "확인할 수 없")


def verdict(s):
    hard, soft = [], []
    for t in s["turns"]:
        ti = t["turn_index"]
        if t.get("error"):
            hard.append(f"t{ti} error")
        sk = t.get("skipped")
        if sk and sk != "normal_end":
            hard.append(f"t{ti} {sk}")
        for k in HARD:
            if t.get(k) is False:
                hard.append(f"t{ti} {k}")
        for k in SOFT:
            if t.get(k) is False:
                soft.append(f"t{ti} {k}")
    if s.get("loop_repeats"):
        soft.append("loop")
    return ("실패" if hard else "부분" if soft else "통과"), hard + soft


def squash(x: str) -> str:
    return re.sub(r"\s+", "", x or "")


def ds5_detail(results):
    rows = []
    for r in results:
        g = r["dataset_group"]
        if not g.startswith("DS-5"):
            continue
        t = r["turns"][0]
        exp, resp = t["expected"], t.get("response") or {}
        body = squash(resp.get("answer_body") or resp.get("answer") or "")
        row = {"sid": r["session_id"], "group": g, "route": resp.get("route"), "type": resp.get("type"),
               "confidence": resp.get("confidence"), "latency": resp.get("elapsed_seconds")}
        if g == "DS-5A":
            claims = exp.get("numeric_claims") or []
            hit = [c["name"] for c in claims if any(squash(f) in body for f in c.get("accepted_forms", []))]
            row["claims_hit"], row["claims_n"] = len(hit), len(claims)
            row["claims_miss"] = [c["name"] for c in claims if c["name"] not in hit]
            ev = resp.get("evidence") or []
            want = {(e["document_id"], e["page_number"]) for e in exp.get("evidence_any") or []}
            top3 = {(e.get("document_id"), e.get("page_number")) for e in ev if (e.get("rank") or 99) <= 3}
            row["page_hit3"] = bool(want & top3)
            cites = set(resp.get("citations") or [])
            row["cite_hit"] = any(p in cites for (_, p) in want)
        elif g == "DS-5B":
            row["abstain"] = resp.get("route") == "abstain" or any(w in (resp.get("answer") or "") for w in ABSTAIN_WORDS)
            row["cited"] = bool(resp.get("citations"))
        rows.append(row)
    return rows


DATASET = Path(__file__).resolve().parents[2] / "테스트데이터_본시험" / "e2e_golden_dataset.jsonl"


def current_labels():
    """현재 데이터셋의 DS-5A 정답 라벨(numeric_claims, evidence_any). 실행 결과에는 실행 당시 라벨이 복사돼
    있어, 라벨을 정정하면(2026-12-18 MT_DS5A_023) 지난 실행도 정정된 라벨로 다시 판정해야 한다."""
    out = {}
    if not DATASET.is_file():
        return out
    for line in DATASET.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        s = json.loads(line)
        for t in s.get("turns") or []:
            exp = t.get("expected") or {}
            if "numeric_claims" in exp or "evidence_any" in exp:
                out[(s["session_id"], t.get("turn_index"))] = exp
    return out


def load_run(spec):
    folder, label = spec.rsplit(":", 1)
    folder = Path(folder)
    scores = json.loads((folder / "auto_scores.json").read_text(encoding="utf-8"))
    results = [json.loads(l) for l in (folder / f"results_{label}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    labels = current_labels()
    for r in results:
        for t in r["turns"]:
            cur = labels.get((r["session_id"], t.get("turn_index")))
            if cur:
                for k in ("numeric_claims", "evidence_any"):
                    if k in cur:
                        t["expected"][k] = cur[k]
    return scores, results


def main(args):
    runs = {}
    for a in args:
        n, spec = a.split("=", 1)
        runs[n] = load_run(spec)
    names = list(runs)

    print("## 그룹별 세션 판정(통과·부분·실패)\n")
    print("| 그룹 | 세션 | " + " | ".join(names) + " |")
    print("| --- | ---: |" + " --- |" * len(names))
    groups = sorted({s["group"] for s in runs[names[0]][0]["scores"]})
    tot = {n: Counter() for n in names}
    for g in groups:
        cells, cnt = [], 0
        for n in names:
            ss = [s for s in runs[n][0]["scores"] if s["group"] == g]
            cnt = len(ss)
            v = Counter(verdict(s)[0] for s in ss)
            tot[n].update(v)
            cells.append(f"{v['통과']}·{v['부분']}·{v['실패']}")
        print(f"| {g} | {cnt} | " + " | ".join(cells) + " |")
    print("| **합계** | 160 | " + " | ".join(f"**{tot[n]['통과']}·{tot[n]['부분']}·{tot[n]['실패']}**" for n in names) + " |")

    print("\n## 턴 지표\n")
    print("| 지표 | " + " | ".join(names) + " |")
    print("| --- |" + " ---: |" * len(names))
    cs = {}
    for n in names:
        c = Counter()
        for s in runs[n][0]["scores"]:
            for t in s["turns"]:
                for k, v in t.items():
                    if isinstance(v, bool):
                        c[k + "_n"] += 1
                        c[k] += int(v)
        cs[n] = c
    for k in HARD + SOFT + ("clarify_not_needed",):
        print(f"| {k} | " + " | ".join(f"{cs[n][k]}/{cs[n][k + '_n']}" for n in names) + " |")

    print("\n## 그룹별 실패 사유(건수)\n")
    for n in names:
        reasons = defaultdict(Counter)
        for s in runs[n][0]["scores"]:
            for w in verdict(s)[1]:
                reasons[s["group"]][w.split(" ", 1)[1]] += 1
        print(f"**{n}**: " + "; ".join(f"{g} " + ", ".join(f"{k} {v}" for k, v in c.most_common()) for g, c in sorted(reasons.items())) + "\n")

    print("\n## 응답 시간(초, 턴 기준)\n")
    print("| 그룹 | " + " | ".join(f"{n} 중앙값 / 최대" for n in names) + " |")
    print("| --- |" + " ---: |" * len(names))
    for g in groups:
        cells = []
        for n in names:
            lat = [t["latency_s"] for s in runs[n][0]["scores"] if s["group"] == g for t in s["turns"] if t.get("latency_s") is not None]
            cells.append(f"{statistics.median(lat):.1f} / {max(lat):.1f}" if lat else "—")
        print(f"| {g} | " + " | ".join(cells) + " |")

    for n in names:
        rows = ds5_detail(runs[n][1])
        a = [r for r in rows if r["group"] == "DS-5A"]
        b = [r for r in rows if r["group"] == "DS-5B"]
        print(f"\n## DS-5 상세: {n}\n")
        full = sum(r["claims_hit"] == r["claims_n"] for r in a)
        print(f"- DS-5A 필수 수치 모두 포함: {full}/{len(a)}, 수치 단위 {sum(r['claims_hit'] for r in a)}/{sum(r['claims_n'] for r in a)}")
        print(f"- DS-5A Page_Hit@3: {sum(r['page_hit3'] for r in a)}/{len(a)}, 인용 쪽 적중: {sum(r['cite_hit'] for r in a)}/{len(a)}")
        print(f"- DS-5B 보류: {sum(r['abstain'] for r in b)}/{len(b)}, 보류인데 매뉴얼 인용: {sum(r['abstain'] and r['cited'] for r in b)}")
        print("\n| 세션 | route | 수치 | 누락 | Page@3 | 인용 |")
        print("| --- | --- | ---: | --- | :---: | :---: |")
        for r in a:
            print(f"| {r['sid']} | {r['route']} | {r['claims_hit']}/{r['claims_n']} | {', '.join(r['claims_miss']) or '—'} | "
                  f"{'O' if r['page_hit3'] else 'X'} | {'O' if r['cite_hit'] else 'X'} |")
        print("\n| DS-5B 세션 | route | 보류 | 인용 |")
        print("| --- | --- | :---: | :---: |")
        for r in b:
            print(f"| {r['sid']} | {r['route']} | {'O' if r['abstain'] else 'X'} | {'O' if r['cited'] else '—'} |")

    print("\n## 세션별 판정\n")
    print("| 세션 | " + " | ".join(names) + " |")
    print("| --- |" + " --- |" * len(names))
    for s0 in runs[names[0]][0]["scores"]:
        cells = []
        for n in names:
            s = next((x for x in runs[n][0]["scores"] if x["session_id"] == s0["session_id"]), None)
            if not s:
                cells.append("—")
                continue
            v, why = verdict(s)
            cells.append(v + (f" ({', '.join(why)})" if why else ""))
        print(f"| {s0['session_id']} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main(sys.argv[1:])
