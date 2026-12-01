import json,sys
A,B=[{(s['dataset'],s['session_id']):s for s in map(json.loads,open(sys.argv[i]+'/results_on.jsonl',encoding='utf-8'))} for i in (1,2)]
import collections
for k,s in B.items():
  for i,t in enumerate(s['turns']):
    at=A[k]['turns']; a=at[i] if i<len(at) else {}
    r,q=t.get('response') or {},a.get('response') or {}
    x=lambda o,d:(d.get('type'),d.get('route'),d.get('matched_faq_id'),o.get('skipped'))
    if x(t,r)!=x(a,q):
      m=r.get('scenario_match') or {}; e=t.get('expected') or {}
      print('##',k[1],'t%d'%t['turn_index'],t['kind'],'|',str(t.get('sent'))[:70],'\n  ON ',x(a,q),a.get('wall_s'),'\n  OFF',x(t,r),t.get('wall_s'),'conf',r.get('confidence'),'grader',r.get('grader_verdict'),'\n  match',m.get('decision'),m.get('matched_id'),round(m.get('best_score') or 0,3),round(m.get('second_score') or 0,3),'| cands ON',[c.get('faq_id') for c in ((q.get('clarify') or {}).get('candidates') or [])],'\n  exp',e.get('response_type'),e.get('target_faq_ids'),e.get('acceptable_faq_ids'),e.get('route_in'),'facts',json.dumps(e.get('answer_facts'),ensure_ascii=False)[:300],'\n  ANS',(r.get('answer_body') or '').replace('\n',' ')[:600])
for n,D in (('ON',A),('OFF',B)):
  w=collections.defaultdict(list)
  for s in D.values():
    for t in s['turns']:
      if t.get('response'): w[(t['response'].get('route') if t['response'].get('type')!='clarify' else 'clarify')].append(t['wall_s'])
  print(n,{k:(len(v),round(sum(v)/len(v),1)) for k,v in w.items()},'total',round(sum(map(sum,w.values())),1))
