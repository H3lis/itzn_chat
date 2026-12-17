"""7단계 집계: auto_scores 여러 개를 받아 지표·세션 판정 표를 만든다.
사용: python s7_analyze.py name=path [name=path ...]  > out.md
"""
import json
import sys
from collections import Counter

HARD = ("route_ok", "type_ok", "faq_ok", "scenario_ok", "position_ok", "clarify_required_ok")
SOFT = ("followup_ok", "areas_ok", "clarify_pool_ok")


def verdict(s):
    hard_fail, soft_fail = [], []
    for t in s["turns"]:
        if t.get("error"):
            hard_fail.append(f"t{t['turn_index']} error")
        sk = t.get("skipped")
        if sk and sk != "normal_end":
            hard_fail.append(f"t{t['turn_index']} {sk}")
        for k in HARD:
            if t.get(k) is False:
                hard_fail.append(f"t{t['turn_index']} {k}")
        for k in SOFT:
            if t.get(k) is False:
                soft_fail.append(f"t{t['turn_index']} {k}")
    if s.get("loop_repeats"):
        soft_fail.append("loop")
    return ("실패" if hard_fail else "부분" if soft_fail else "통과"), hard_fail + soft_fail


def metrics(d):
    c = Counter()
    for s in d["scores"]:
        for t in s["turns"]:
            for k, v in t.items():
                if isinstance(v, bool):
                    c[k + "_n"] += 1
                    c[k] += int(v)
        if s["group"].startswith("DS-4"):
            for t in s["turns"]:
                if t["kind"] != "followup_click" or t.get("skipped") == "normal_end":
                    continue
                c["ds4_avail_n"] += 1
                c["ds4_avail"] += int(t.get("skipped") != "availability_failure" and not t.get("skipped"))
            c["ds4_loop_sessions"] += int(bool(s.get("loop_repeats")))
            c["ds4_sessions"] += 1
    v = Counter(verdict(s)[0] for s in d["scores"])
    return c, v


def main(args):
    runs = {}
    for a in args:
        n, p = a.split("=", 1)
        runs[n] = json.load(open(p, encoding="utf-8"))
    names = list(runs)
    ms = {n: metrics(runs[n]) for n in names}
    print("| 지표 | " + " | ".join(names) + " |")
    print("| --- |" + " ---: |" * len(names))
    v_line = [f"{ms[n][1]['통과']}·{ms[n][1]['부분']}·{ms[n][1]['실패']}" for n in names]
    print("| 세션 판정(통과·부분·실패) | " + " | ".join(v_line) + " |")
    for k in HARD + SOFT + ("ds4_avail",):
        print(f"| {k} | " + " | ".join(f"{ms[n][0][k]}/{ms[n][0][k + '_n']}" for n in names) + " |")
    print("| DS-4 순환 세션 | " + " | ".join(f"{ms[n][0]['ds4_loop_sessions']}/{ms[n][0]['ds4_sessions']}" for n in names) + " |")
    print()
    print("| 세션 | " + " | ".join(names) + " |")
    print("| --- |" + " --- |" * len(names))
    sids = []
    for n in names:
        for s in runs[n]["scores"]:
            if (s["dataset"], s["session_id"]) not in sids:
                sids.append((s["dataset"], s["session_id"]))
    for key in sids:
        cells = []
        for n in names:
            s = next((x for x in runs[n]["scores"] if (x["dataset"], x["session_id"]) == key), None)
            if not s:
                cells.append("—")
                continue
            vv, why = verdict(s)
            cells.append(vv + (f" ({', '.join(why)})" if why else ""))
        print(f"| {key[1]} | " + " | ".join(cells) + " |")


if __name__ == "__main__":
    main(sys.argv[1:])
