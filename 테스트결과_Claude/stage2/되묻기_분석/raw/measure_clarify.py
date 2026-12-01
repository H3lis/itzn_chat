import sys,json,re
sys.path.insert(0,'.')  # 저장소 루트에서 실행
from chatbot_demo_v2.config.settings import load_settings
from chatbot_demo_v2.scenario.loader import load_faq
from chatbot_demo_v2.scenario.matcher import SemanticScenarioMatcher, normalize_text
from chatbot_demo_v2.graph.nodes import _clarify_candidates
from chatbot_demo_v2.graph.routing import decide_route
from chatbot_demo_v2.rag.llm_helper import LlmHelper
from chatbot_demo_v2.prompts.loader import PromptLoader
from dataclasses import asdict
s=load_settings(); m=SemanticScenarioMatcher(load_faq(s.faq_path),threshold=s.scenario_match_threshold,margin=s.scenario_match_margin,settings=s)
qs=set()
for it in json.load(open('chatbot_demo_v2/data/eval_set.json',encoding='utf-8'))['items']: qs.add(it['question'])
qs|=set("""로그인이 안 돼요
학교에서 새로운 AP를 설치하고 싶어.
교실 인터넷 연결이 안 됩니다.
AP가 이상해요
공유기를 바꾸고 싶어요
태블릿이 안 돼요
와이파이가 안 잡혀요
인증이 안 돼요
케이블이 빠졌어요
스위치 불빛이 이상해요
방화벽 때문에 사이트가 안 열려요
IP 주소 충돌이 났어요
프린터가 연결이 안 돼요
회선을 바꾸고 싶어요
요금이 궁금해요
신청서를 잘못 냈어요
승인이 안 돼요
장비를 새로 사고 싶어요
장비가 오래됐어요
랜선이 고장난 것 같아요
서버실 온도가 높아요
관제 화면이 안 나와요
트래픽이 많아요
학교 이름이 바뀌었어요
담당자가 바뀌었어요
공사를 해서 선을 옮겨야 해요
전자칠판 인터넷이 안 돼요
노트북만 인터넷이 안 돼요
외부 강사가 와이파이를 쓰고 싶대요
와이파이 신호가 약해요
교실을 옮겼어요
비밀번호가 안 맞아요
알림이 자꾸 와요
점검을 받고 싶어요
보안이 걱정돼요
유튜브가 끊겨요""".split('\n'))
llm=LlmHelper(s); P=PromptLoader(s.prompts_dir); out=[]
for q in sorted(qs):
    n=normalize_text(q); mr=m.match(n); d=asdict(mr)
    if 'scale' not in d: d['scale']=getattr(mr,'scale',None)
    r,_=decide_route({'input_type':'text','scenario_match':d},clarify_enabled=True,clarify_min_score=s.clarify_min_score)
    if r!='clarify': continue
    c=_clarify_candidates(m,n,d,s)
    if not c or (len(c)==1 and d['decision']=='reject_ambiguous'): continue
    msgs=[]
    for _ in range(2 if len(c)==1 else 1):
        msgs.append(llm.chat(P.render_optional('supervisor_clarify',question=q,history='(첫 질문)',candidates_text='\n'.join(f"{i+1}. {x['question']}" for i,x in enumerate(c)))))
    out.append(dict(q=q,scale=d.get('scale'),dec=d['decision'],c=c,msgs=msgs))
    print('\nQ',q,'|',d.get('scale'),len(c))
    for x in c: print('   C',x['faq_id'],x['score'],x['question'])
    for t in msgs: print('   M',(t or 'NONE').replace('\n',' '))
one=[o for o in out if len(o['c'])==1]; 
print('\nTOTAL q',len(qs),'clarify',len(out),'single',len(one),'multi',len(out)-len(one))
print('single msgs',sum(len(o['msgs']) for o in one),'none',sum(x is None for o in one for x in o['msgs']),'with ②',sum('②' in (x or '') for o in one for x in o['msgs']))
print('backend',s.rag_backend)
json.dump(out,open(sys.argv[1],'w',encoding='utf-8'),ensure_ascii=False)
