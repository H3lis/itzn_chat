import sys; sys.path.insert(0,'.')
from dataclasses import asdict
from chatbot_demo_v2.config.settings import load_settings
from chatbot_demo_v2.scenario.loader import load_faq
from chatbot_demo_v2.scenario.matcher import SemanticScenarioMatcher, ScenarioMatcher, normalize_text
from chatbot_demo_v2.graph.nodes import _clarify_candidates
from chatbot_demo_v2.graph.routing import decide_route
s=load_settings(); f=load_faq(s.faq_path)
M={'semantic':SemanticScenarioMatcher(f,threshold=s.scenario_match_threshold,margin=s.scenario_match_margin,settings=s),
   'fuzz':ScenarioMatcher(f,threshold=0.9,margin=0.05)}
pairs=[('비밀번호를 바꾸고 싶어요','비밀번호를 바꾸고싶어요'),('인터넷이 안 돼요','인터넷이 안돼요'),('와이파이가 안 잡혀요','와이파이가 안잡혀요'),('속도가 너무 느린데요','속도가 너무느린데요'),('노트북만 인터넷이 안 돼요','노트북만 인터넷이 안돼요'),('교실 인터넷 연결이 안 됩니다.','교실 인터넷 연결이 안됩니다.')]
for p in pairs:
  for q in p:
    for name,m in M.items():
      if name=='fuzz' and p is not pairs[0]: continue
      n=normalize_text(q); d=asdict(m.match(n))
      r,why=decide_route({'input_type':'text','scenario_match':d,'user_input':q,'normalized_question':n},clarify_enabled=s.clarify_enabled,clarify_min_score=s.clarify_min_score)
      c=_clarify_candidates(m,n,d,s) if r=='clarify' else []
      top=m.top_candidates(n,k=3)
      print(name,'|',q,'|',d['decision'],round(d['best_score'],3),round(d['second_score'],3),d.get('scale'),'->',r,len(c),'|',[(x['faq_id'],round(x['score'],3)) for x in top])
