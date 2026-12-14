"""정규화 엔진 회귀 하네스: python norm_harness.py <out.json>
질문 출처: 파일럿 3종 데이터셋, eval_set.json, faq.json(질문+별칭). 운영과 같은 조건(LLM 재작성 OFF).
"""
import json, re, sys, glob
from pathlib import Path
ROOT = Path(r"C:/Users/ITZN/Desktop/챗봇")
sys.path.insert(0, str(ROOT))
from chatbot_demo_v2.robustness_tool.core import SpokenRobustnessEngine

qs = {}
def add(q, src):
    if isinstance(q, str) and re.search(r"[가-힣A-Za-z]", q) and 2 <= len(q) <= 300:
        qs.setdefault(q.strip(), src)

KEYS = {"message", "text", "input", "user_input", "question", "utterance", "query"}
def walk(o, src):
    if isinstance(o, dict):
        for k, v in o.items():
            if k in KEYS and isinstance(v, str):
                add(v, src)
            else:
                walk(v, src)
    elif isinstance(o, list):
        for v in o:
            walk(v, src)

for f in ["테스트데이터_Claude/pilot_dataset.jsonl", "테스트데이터_Codex/pilot_dataset.jsonl",
          "테스트데이터_Gemini/pilot_e2e_dataset.jsonl"]:
    for line in open(ROOT / f, encoding="utf-8"):
        if line.strip():
            walk(json.loads(line), f.split("/")[0])
ev = json.load(open(ROOT / "chatbot_demo_v2/data/eval_set.json", encoding="utf-8"))
walk(ev, "eval_set")
faq = json.load(open(ROOT / "chatbot_demo_v2/data/faq.json", encoding="utf-8"))
for e in faq.get("entries") or faq.get("items") or []:
    add(e.get("question"), "faq")
    for a in e.get("aliases") or e.get("similar_questions") or []:
        add(a, "faq_alias")

class Cfg:
    robustness_llm_rewrite_enabled = False
eng = SpokenRobustnessEngine(backend=None, config=Cfg())
out = {q: {"src": src, "final": eng.run(q)["final_query"]} for q, src in qs.items()}
json.dump(out, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=0)
from collections import Counter
print(len(out), Counter(v["src"] for v in out.values()))
print("changed by engine:", sum(1 for q, v in out.items() if v["final"] != q))
