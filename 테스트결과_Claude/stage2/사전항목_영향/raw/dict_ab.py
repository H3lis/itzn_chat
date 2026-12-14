import json,re,sys,httpx
S=sys.argv[1]; reps=int(sys.argv[2]) if len(sys.argv)>2 else 1
qs=json.load(open(S+"/dict_queries.json",encoding="utf-8"))
def fid(r):
    for t in r.get("trace") or []:
        m=re.search(r"FAQ 모범답변 반환\(([^,]+),",t.get("detail",""))
        if m: return m.group(1).strip()
    sm=r.get("scenario_match") or {}
    return sm.get("matched_id") if r.get("route")=="faq" else None
def norm(r):
    for t in r.get("trace") or []:
        if t["node"]=="normalize_input" and "->" in t["detail"]: return t["detail"].split("->",1)[1].strip()
    return None
def best(r):
    for t in r.get("trace") or []:
        m=re.search(r"best=([\d.]+)",t.get("detail","")) if t["node"]=="scenario_matcher" else None
        if m: return float(m.group(1))
out=[]
for it in qs:
    for name,port in (("A",8146),("B",8147)):
        for k in range(reps):
            r=httpx.post(f"http://127.0.0.1:{port}/api/chat",json={"message":it["q"]},timeout=600).json()
            rec={**it,"srv":name,"rep":k,"norm":norm(r),"route":r.get("route") or (r.get("source_meta") or {}).get("type"),
                 "faq":fid(r),"best":best(r),"conf":r.get("confidence"),"answer":(r.get("answer") or "")[:700],
                 "buttons":[c if isinstance(c,str) else (c.get("question") or c.get("label")) for c in ((r.get("clarify") or {}).get("candidates") or [])]}
            out.append(rec); print(name,it["term"],"|",it["q"],"|",rec["route"],rec["faq"],rec["best"],rec["conf"],flush=True)
json.dump(out,open(S+"/dict_ab.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
