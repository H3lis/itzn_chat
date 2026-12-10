"""파일럿 결과의 후속 버튼 품질 집계: python btn_quality.py <results.jsonl> <out.txt>"""
import json, sys
from pathlib import Path
sys.path.insert(0, r"C:/Users/ITZN/Desktop/챗봇")
from chatbot_demo_v2.graph.nodes import _clean_llm_followup, _is_duplicate_topic

rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8")]
out = open(sys.argv[2], "w", encoding="utf-8")
tot = dict(answer_turns=0, turns_with_buttons=0, buttons=0, faq_buttons=0, llm_buttons=0,
           malformed=0, repeat=0, low_faq_rag=0)
for r in rows:
    asked = []
    for t in r["turns"]:
        p = t.get("response") or {}
        if not p:
            continue
        if not isinstance(t.get("sent"), str):
            continue        # 실행기가 버튼 선택을 선택값으로 보낸 턴(실제 화면은 원문 전송)은 제외
        sent = t["sent"]
        prev = list(asked)  # 이전 턴까지 물은 질문만 반복 대상(같은 질문의 FAQ 버튼은 의도한 동작)
        asked.append(sent)
        if p.get("type") != "answer":
            continue
        tot["answer_turns"] += 1
        btns = (p.get("followup") or {}).get("buttons") or []
        cands = {c.get("question"): c for c in ((p.get("clarify") or {}).get("candidates") or [])}
        if btns:
            tot["turns_with_buttons"] += 1
        print(f"## {r['session_id']} t{t['turn_index']} [{p.get('route')}] Q: {sent[:60]}", file=out)
        for b in btns:
            tot["buttons"] += 1
            c = cands.get(b) or {}
            tags = []
            if c.get("faq_id"):
                tot["faq_buttons"] += 1
                sc = c.get("score")
                if p.get("route") == "rag3x" and sc is not None and sc < 0.5:
                    tot["low_faq_rag"] += 1; tags.append(f"LOW {sc:.3f}")
                tags.append(f"FAQ {c['faq_id']}" + (f" {sc:.3f}" if isinstance(sc, (int, float)) else ""))
            else:
                tot["llm_buttons"] += 1
                if not _clean_llm_followup(b):
                    tot["malformed"] += 1; tags.append("MALFORMED")
                tags.append("LLM")
            if prev and (_is_duplicate_topic(b, prev) or (_clean_llm_followup(b) and _is_duplicate_topic(_clean_llm_followup(b), prev))):
                tot["repeat"] += 1; tags.append("REPEAT")
            print(f"   - {b}  [{', '.join(tags)}]", file=out)
print(json.dumps(tot, ensure_ascii=False))
print(json.dumps(tot, ensure_ascii=False), file=out)
