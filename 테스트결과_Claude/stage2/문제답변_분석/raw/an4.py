import os, sys, json
os.environ['CLARIFY_ENABLED']='false'; os.environ['RAG_CACHE_TTL_S']='0'; os.environ['WEB_SEARCH_ENABLED']='false'
sys.path.insert(0,'.')
import chatbot_demo_v2; assert 'iso' in chatbot_demo_v2.__file__
from chatbot_demo_v2.config.settings import load_settings
from chatbot_demo_v2.rag.adapter_util import SubgraphRagAdapter
from chatbot_demo_v2.rag.llm_helper import LlmHelper
s=load_settings(); ad=SubgraphRagAdapter(s); ad.ensure_ready()
from rag3 import metrics
from rag3.retrieve import run_retrieval
cfg=ad._engine.config; be=ad._engine.backend
print('index', cfg.index_dir)
Q=[('L0','로그인이 안 돼요',3),('L1','스쿨넷 이용관리시스템 로그인이 안 돼요',1),('L2','학교 유무선 통합 플랫폼(WEISS) 로그인이 안 돼요',1),('L3','학교(이용기관) 계정으로 로그인이 안 돼요',1),
   ('A0','학교에서 새로운 AP를 설치하고 싶어.',3),('A1','학교에 무선 AP를 추가로 설치하려면 어디에 신청해야 하나요?',1),('A2','AP 신규 설치 신청 절차',1),('A3','새 AP를 설치한 뒤 시스템에 등록하는 방법',1)]
out=[]
for tag,q,n in Q:
    for k in range(n):
        m=metrics.RunMetrics(); rec=dict(tag=tag,q=q,run=k)
        with metrics.run_metrics(m):
            for ev in ad._subgraph.stream({'question':q},stream_mode='updates'):
                for node,u in ev.items():
                    u=u or {}
                    if node=='retrieve' and u.get('retrieval'):
                        r=u['retrieval']; rec.setdefault('retrieve',[]).append([r.get('answer_path'),r.get('rerank_top_score'),[(p['document_name'][:26],p['page_number'],round(p.get('page_score') or 0,4)) for p in r.get('selected_pages') or []]])
                    if node=='crag_rewrite': rec['rewrite']=u.get('rewritten_query')
                    if node=='grade_evidence': rec['grades']=[(d['document_name'][:26],d['page_number'],d['grade']) for d in u.get('grade_detail') or []]; rec['grade_raw']=u.get('grade_raw')
                    for key in ('answer','ans','final_answer','verify','result','history'):
                        if key in u: rec.setdefault('steps',[]).append([node,key,str(u[key])[:1300]])
        out.append(rec); print(json.dumps(rec,ensure_ascii=False)[:5200],flush=True); print()
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False,indent=1)
