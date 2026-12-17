import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'chatbot_demo_v2/ragcore')); sys.path.insert(0, str(ROOT))
from rag3.config import load_config
from rag3.rerank import RemoteHttpReranker
rr = RemoteHttpReranker("http://34.64.143.198:8008/rerank", load_config())
spec = json.load(open(sys.argv[1], encoding='utf-8'))
for q, docs in spec:
    hits = rr.rank(q, docs)
    print('Q', q)
    for h in hits: print('   %.3f' % h.score, docs[h.index])
