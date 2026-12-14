"""사전 항목을 메모리에서만 뺀 채 서버를 띄운다(synonyms.json은 그대로). 사용: serve_ablate.py --port N"""
import os, sys
sys.path.insert(0, r"C:/Users/ITZN/Desktop/챗봇")
from chatbot_demo_v2.robustness_tool import core
ABLATE = [k for k in os.environ.get("DICT_ABLATE", "").split("|") if k]
for k in ABLATE:
    a = core.SINGLE_SYNONYMS.pop(k, None); b = core.COMPOUND_SYNONYMS.pop(k, None)
    print("ablate", k, "single" if a else "", "compound" if b else "", flush=True)
from chatbot_demo_v2.__main__ import main
main()
