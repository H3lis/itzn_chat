"""설계 효과 측정용: 질문별 검색 후보(리랭크 상위 20 청크)를 뽑는다. LLM 호출 없음.

격리 복사본(iso)에서 실행한다. 출력에는 질문 원문과 후보 청크 ID·점수만 남긴다.
"""
import json
import os
import sys
from pathlib import Path

os.environ['RAG_CACHE_TTL_S'] = '0'
sys.path.insert(0, '.')
import chatbot_demo_v2  # noqa: E402
assert 'iso' in chatbot_demo_v2.__file__, chatbot_demo_v2.__file__
from chatbot_demo_v2.config.settings import load_settings  # noqa: E402
from chatbot_demo_v2.rag.adapter_util import SubgraphRagAdapter  # noqa: E402

REPO = Path(sys.argv[1])
s = load_settings()
ad = SubgraphRagAdapter(s)
ad.ensure_ready()
from rag3.retrieve import run_retrieval  # noqa: E402

cfg, be = ad._engine.config, ad._engine.backend
qs = []
for it in json.load(open(REPO / 'chatbot_demo_v2/data/eval_set.json', encoding='utf-8'))['items']:
    qs.append(('eval', it['id'], it['question'], it.get('expected_route'), it.get('must_include')))
for f in sorted(REPO.glob('테스트데이터_*/*.jsonl')):
    for line in open(f, encoding='utf-8'):
        if not line.strip():
            continue
        ses = json.loads(line)
        for t in ses.get('turns', []):
            inp = t.get('input') or {}
            if inp.get('kind') == 'message' and inp.get('text') and not inp.get('substitute_from_fixture'):
                qs.append(('pilot', f"{ses['session_id']}#t{t['turn_index']}", inp['text'],
                           (t.get('expected') or {}).get('route_in'), None))
qs += [('probe', k, q, None, None) for k, q in [
    ('L0', '로그인이 안 돼요'), ('L1', '스쿨넷 이용관리시스템 로그인이 안 돼요'),
    ('L2', '학교 유무선 통합 플랫폼(WEISS) 로그인이 안 돼요'), ('L3', '학교(이용기관) 계정으로 로그인이 안 돼요'),
    ('L4', '이용관리시스템 비밀번호를 잊어버렸어요'), ('L5', '통신사업자로 이용관리시스템에 로그인하는 방법'),
    ('L6', '이용관리시스템 관리자 비밀번호 초기화'), ('A0', '학교에서 새로운 AP를 설치하고 싶어.'),
    ('A3', '새 AP를 설치한 뒤 시스템에 등록하는 방법'), ('W1', '통합관제시스템 개선 방향은?'),
    ('W2', '학교 유무선망 현황 분석 결과 요약해줘')]]
seen, out = set(), []
for src, qid, q, exp, inc in qs:
    if q in seen:
        continue
    seen.add(q)
    r = run_retrieval(q, cfg, be)
    out.append({'src': src, 'id': qid, 'q': q, 'expected_route': exp, 'must_include': inc,
                'path': r.answer_path, 'top': r.rerank_top_score,
                'pages': [(p['document_name'], p['page_number'], p['page_score']) for p in r.selected_pages],
                'cands': r.candidate_chunks or []})
    print(len(out), src, qid, round(r.rerank_top_score or 0, 3), flush=True)
json.dump(out, open(sys.argv[2], 'w', encoding='utf-8'), ensure_ascii=False)
print('done', len(out))
