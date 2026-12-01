import json,sys
A,B=[{(s['dataset'],s['session_id']):s for s in map(json.loads,open(sys.argv[i]+'/results_on.jsonl',encoding='utf-8'))} for i in (1,2)]
F={e['question'].strip():e['id'] for e in json.load(open('chatbot_demo_v2/data/faq.json',encoding='utf-8'))['entries']}
for k,s in B.items():
  for i,t in enumerate(s['turns']):
    r=t.get('response') or {}; q=(A[k]['turns'][i].get('response') or {}) if i<len(A[k]['turns']) else {}
    if r.get('route')!=q.get('route') or r.get('route')=='rag3x':
      print('##',k[1],'t%d'%t['turn_index'],str(t.get('sent'))[:60].replace('\n',' '),'|',q.get('route'),'->',r.get('route'),r.get('matched_faq_id'))
      print('   전',(q.get('followup') or {}).get('buttons')); print('   후',[(b,F.get(b),next((round(c['score'],3) for c in ((r.get('clarify') or {}).get('candidates') or []) if c.get('question')==b and c.get('score')),None)) for b in (r.get('followup') or {}).get('buttons') or []], 'tag' if '<followup' in (r.get('answer') or '') else '')
