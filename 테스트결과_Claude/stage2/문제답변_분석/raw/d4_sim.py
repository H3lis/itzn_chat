"""2·3번 설계안 효과 모의 계산: 저장된 검색 후보(상위 20 청크)의 점수만 바꿔 다시 줄 세운다."""
import json
import re
import sys
from collections import Counter

D = json.load(open(sys.argv[1], encoding='utf-8'))
ps = json.load(open(sys.argv[2], encoding='utf-8'))
slug2name = {v['meta']['doc_slug']: v['meta']['document_name'] for v in ps.values()}

BG = ('WEISS-DE-001-(컨설팅)완료보고서-3', 'WEISS-DE-001-(컨설팅)완료보고서-4', 'WEISS-DS-001-현황분석서')
BG_Q = re.compile(r'컨설팅|개선\s*(안|방향|방안|계획)|현황\s*분석|분석\s*결과|구축\s*사업|보고서')
PROV_Q = re.compile(r'통신\s*사업자|사업자\s*(로|으로|가|용)')
ADM_Q = re.compile(r'(최고|일반)?\s*관리자|교육청\s*(담당|관리)|NIA|운영\s*담당자')


def audience(name, page):
    if name.startswith('이용관리_'):
        return 'school' if page <= 34 else ('provider' if page <= 64 else 'admin')
    if name.startswith('통합관제(최고관리자)'):
        return 'admin'
    return 'common'


def kind(name):
    return 'background' if name.startswith(BG) else 'guide'


def weight(q, name, page, mode):
    w = 1.0
    if kind(name) == 'background' and not BG_Q.search(q):
        w *= 0 if mode['bg'] == 'exclude' else mode['bg']
    a = audience(name, page)
    if a == 'provider' and not PROV_Q.search(q):
        w *= mode['aud']
    if a == 'admin' and not ADM_Q.search(q):
        w *= mode['aud']
    return w


def rerank(item, mode):
    pages = {}
    for c in item['cands']:
        name = slug2name.get(c['doc_slug'], c['doc_slug'])
        s = c['final_score'] * weight(item['q'], name, c['page_number'], mode)
        k = (name, c['page_number'])
        pages[k] = max(pages.get(k, -1e9), s)
    top = sorted(pages.items(), key=lambda kv: -kv[1])
    return [(k[0], k[1], round(v, 4)) for k, v in top[:6] if v > 0]


MODES = {'현재': None,
         'A 배경 0.5·대상 0.5': {'bg': 0.5, 'aud': 0.5},
         'B 배경 제외·대상 0.5': {'bg': 'exclude', 'aud': 0.5},
         'C 배경 제외·대상 0.3': {'bg': 'exclude', 'aud': 0.3}}
FLOOR = 0.1
rows = []
for it in D:
    # 비교 기준도 같은 방식(가중치 1)으로 다시 계산한다. 원래 기준 미달(답 없음)이던 질문은 그대로 둔다.
    base = rerank(it, {'bg': 1.0, 'aud': 1.0}) if it['path'] != 'none' else []
    base_hit = [(n, p) for n, p, _ in base if kind(n) == 'background' or audience(n, p) in ('provider', 'admin')]
    r = {'id': it['id'], 'src': it['src'], 'q': it['q'], 'top': it['top'],
         'base_top1': base[0][:2] if base else None, 'flagged_in_top6': len(base_hit)}
    for name, mode in MODES.items():
        if mode is None:
            continue
        new = rerank(it, mode) if base else []
        r[name] = {'top1': new[0][:2] if new else None, 'top_score': new[0][2] if new else 0,
                   'below_floor': bool(base) and ((not new) or new[0][2] < FLOOR),
                   'changed_top1': (new[0][:2] if new else None) != r['base_top1'],
                   'pages': new}
    rows.append(r)

print('질문', len(rows), Counter(r['src'] for r in rows))
print('현재 상위 6쪽에 배경·비대상 쪽이 1개 이상 있는 질문:', sum(r['flagged_in_top6'] > 0 for r in rows))
print('현재 1위가 배경·비대상 쪽인 질문:',
      sum(1 for r in rows if r['base_top1'] and (kind(r['base_top1'][0]) == 'background'
                                                 or audience(*r['base_top1']) in ('provider', 'admin'))))
for name in list(MODES)[1:]:
    ch = [r for r in rows if r['base_top1'] and r[name]['changed_top1']]
    bf = [r for r in rows if r[name]['below_floor']]
    print(f'\n== {name}: 1위 바뀜 {len(ch)}, 새로 기준 미달 {len(bf)}')
    for r in ch:
        print(f"  [{r['src']}] {r['id']} {r['q'][:38]} | {r['base_top1'][0][:22]} p{r['base_top1'][1]} -> "
              f"{(r[name]['top1'] or ('-', 0))[0][:22]} p{(r[name]['top1'] or ('-', 0))[1]} ({r[name]['top_score']})")
    for r in bf:
        print('  기준미달:', r['id'], r['q'][:40], r['top'], '->', r[name]['top_score'])
json.dump(rows, open(sys.argv[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
