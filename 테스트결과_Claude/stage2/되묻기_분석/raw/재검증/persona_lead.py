import sys, json
sys.path.insert(0, '.')
from chatbot_demo_v2.config.settings import load_settings
from chatbot_demo_v2.rag.llm_helper import LlmHelper
from chatbot_demo_v2.prompts.loader import PromptLoader
from chatbot_demo_v2.graph.nodes import _clean_clarify_lead, _render_persona_prompts
from types import SimpleNamespace as N
s = load_settings(); llm, P = LlmHelper(s), PromptLoader(s.prompts_dir)
print('backend', s.rag_backend, 'persona', s.persona_prompts_enabled, 'faq_model', s.faq_composer_model)
full, files = _render_persona_prompts(N(settings=s, prompts=P), 'clarify')
only = P.render_optional('persona/persona').strip()
qs = [o['q'] for o in json.load(open('테스트결과_Claude/stage2/되묻기_분석/raw/재검증/after_messages.json', encoding='utf-8')) if o['n'] >= 2]
out = []
for q in qs:
    base = P.render_optional('supervisor_clarify', question=q, history='(첫 질문)')
    r = dict(q=q)
    for k, pre in (('none', ''), ('persona', only + '\n\n'), ('all3', full + '\n\n')):
        raw = llm.chat(pre + base); r[k] = raw; r[k + '_used'] = _clean_clarify_lead(raw)
    out.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
json.dump(out, open(sys.argv[1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
