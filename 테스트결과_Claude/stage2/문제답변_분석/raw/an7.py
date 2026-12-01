import json,re,collections
SP='C:/Users/ITZN/AppData/Local/Temp/claude/ba42ac5946628a90/0395caf9-5ee2-4d87-a28d-295d0853de5a/scratchpad'
for st in ('stage2c','stage2d','stage2e'):
    n=ab=0; ex=[]; w1=wa=0; low=[]
    for l in open(f'{SP}/{st}/results_on.jsonl',encoding='utf-8'):
        s=json.loads(l)
        for t in s['turns']:
            r=t.get('response') or {}
            if r.get('route')!='rag3x' or r.get('type')!='answer': continue
            n+=1; m=r.get('source_meta') or {}; top=m.get('rerank_top_score') or 0
            ev=[e.get('document_name','') for e in r['evidence']]
            w1+=bool(ev and ev[0].startswith('WEISS')); wa+=any(x.startswith('WEISS') for x in ev)
            if top<0.5: low.append((s['session_id'],t['turn_index'],round(top,3),r['confidence']))
            if r['confidence']=='abstain': ab+=1; ex.append((s['session_id'],t['turn_index'],str(t['sent'])[:30],r['composed'],round(top,3),(r['answer_body'] or '')[:110].replace('\n',' ')))
    print(st,'rag',n,'abstain답변',ab,'근거1위 컨설팅',w1,'포함',wa,'\n  low',low)
    for e in ex: print('   ',e)
ps=json.load(open('chatbot_demo_v2/ragdata/index/page_store.json',encoding='utf-8'))
for v in ps.values():
    m=v['meta']; t=v['text'].replace('\x01',' ')
    if '비밀번호' in t and re.search(r'\d+ ?~? ?\d* ?자',t):
        h=re.findall(r'.{0,40}\d+ ?~? ?\d* ?자(?:리)?.{0,50}',t.replace('\n',' '))
        h=[x for x in h if '비밀번호' in x or '영문' in x]
        if h: print(m['document_name'][:30],'p',m['page_number'],'|',h[0])
print(collections.Counter(v['meta']['document_name'][:14] for v in ps.values()))
for v in ps.values():
    m=v['meta']
    if m['document_name'].startswith('이용관리_2026') and m['page_number'] in (2,3,4,34,35,64,65): print('--',m['page_number'],v['text'].replace('\x01',' ').replace('\n',' ')[:330])
