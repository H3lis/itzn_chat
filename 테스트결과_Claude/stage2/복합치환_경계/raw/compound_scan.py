"""복합 동의어가 어절 중간에서 걸리는 경우를 실제 문장에서 센다. 사용: compound_scan.py <scratch> <out.json>"""
import json, re, sys
from collections import defaultdict
ROOT = r"C:/Users/ITZN/Desktop/챗봇"
S, OUT = sys.argv[1], sys.argv[2]
comp = json.load(open(ROOT + "/chatbot_demo_v2/robustness_tool/synonyms.json", encoding="utf-8"))["compound_synonyms"]
texts = []
for q in json.load(open(S + "/norm_dict.json", encoding="utf-8")):
    texts.append(("질문", q))
faq = json.load(open(ROOT + "/chatbot_demo_v2/data/faq.json", encoding="utf-8"))
for e in faq.get("entries") or faq.get("items"):
    texts.append(("FAQ", e.get("question") or "")); texts.append(("FAQ답변", e.get("answer") or ""))
ps = json.load(open(ROOT + "/chatbot_demo_v2/ragdata/index/page_store.json", encoding="utf-8"))
def strings(o):
    if isinstance(o, str): yield o
    elif isinstance(o, dict):
        for v in o.values(): yield from strings(v)
    elif isinstance(o, list):
        for v in o: yield from strings(v)
seen = set()
for s in strings(ps):
    if len(s) > 20 and s not in seen:
        seen.add(s); texts.append(("문서", s))
# 어절 끝에 붙어도 괜찮은 조사(엔진이 받침 보정하는 것 + 그대로 둬도 되는 것)
OK_TAIL = re.compile(r"^(?:으로|로|이|가|은|는|을|를|과|와|에서|에게|에|의|도|만|까지|부터|이나|나|이랑|랑|들|입니다|이에요|예요|이요|요)$")
res = defaultdict(lambda: {"clean": 0, "tail_ok": 0, "left_mid": [], "right_mid": []})
for src, t in texts:
    for k in comp:
        for m in re.finditer(re.escape(k), t):
            L = t[m.start() - 1] if m.start() > 0 else " "
            tail = re.match(r"[가-힣A-Za-z0-9]*", t[m.end():]).group(0)
            lw = re.search(r"[가-힣A-Za-z0-9]*$", t[:m.start()]).group(0)
            ctx = (lw + "[" + k + "]" + tail)
            r = res[k]
            if re.match(r"[가-힣A-Za-z0-9]", L):
                r["left_mid"].append((src, ctx))
            elif tail and not OK_TAIL.match(tail):
                r["right_mid"].append((src, ctx))
            elif tail:
                r["tail_ok"] += 1
            else:
                r["clean"] += 1
out = {}
for k in comp:
    r = res.get(k)
    if not r: continue
    out[k] = {"to": comp[k], "clean": r["clean"], "tail_ok": r["tail_ok"],
              "left_mid": len(r["left_mid"]), "right_mid": len(r["right_mid"]),
              "left_ex": sorted({c for _, c in r["left_mid"]})[:8],
              "right_ex": sorted({c for _, c in r["right_mid"]})[:12]}
json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(f"{'항목':<14}{'→':<12}{'경계OK':>6}{'조사':>6}{'왼쪽중간':>8}{'오른쪽중간':>10}")
for k, v in sorted(out.items(), key=lambda x: -(x[1]["left_mid"] + x[1]["right_mid"])):
    print(f"{k:<14}{v['to']:<12}{v['clean']:>6}{v['tail_ok']:>6}{v['left_mid']:>8}{v['right_mid']:>10}")
    for c in v["left_ex"][:4]: print("     L:", c)
    for c in v["right_ex"][:6]: print("     R:", c)
