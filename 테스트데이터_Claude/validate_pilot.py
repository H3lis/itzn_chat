"""파일럿 데이터셋(Claude·Codex·Gemini)과 본시험 데이터셋 정적 검증 스크립트.

저장소 루트에서 실행한다.
    .venv\\Scripts\\python.exe -X utf8 테스트데이터_Claude\\validate_pilot.py            # 네 세트 모두
    .venv\\Scripts\\python.exe -X utf8 테스트데이터_Claude\\validate_pilot.py 본시험      # 본시험 160세션만
    .venv\\Scripts\\python.exe -X utf8 테스트데이터_Claude\\validate_pilot.py Codex      # 한 세트만

검사 항목
1. JSONL 파싱, 필수 키, session_id 중복(세트 간 포함), turn_index 연속성, input.kind 규격
2. 7단계 공통 스키마: 되묻기 선택은 faq_id, 번호 선택은 select_by_position, 후보는 clarify_required_groups·
   clarify_allowed_ids, 시나리오 노드는 target_scenario_node_ids, route_in 값은 실제 route 값
3. 참조한 FAQ ID가 faq.json에 존재(통합된 ID는 aliases[].merged_from 으로 인정)
4. 시나리오 턴의 node/option 존재와 다음 노드 전이 일치
5. 합성 픽스처 슬롯 치환 가능 여부
6. 근거 문서 ID가 ragdata/source_parsed 의 slug이고 페이지가 범위 안에 있는지
7. DS-2 입력이 FAQ 질문·별칭과 똑같지 않은지(정확 일치면 정규화를 건너뛴다)
8. 그룹별 세션 수(comparison_core=false 세션은 세트 비교에서 뺀다)
9. CL_DS5A 근거 PDF 해시와 표 셀 문자열, DS-2 정규화 기대값, DS-5C 1차 규칙 마스킹 평문 잔존 0건

9의 정규화·마스킹은 실서버가 아닌 로컬 모듈 기준 사전 점검이다. 기대 정규화 결과가 없는 세트(Codex·Gemini)는
금지 조각과 보호 어근만 보고, 어긋나면 [WARN]으로만 적는다(라벨이 아니라 제품 동작이라서).
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "chatbot_demo_v2"))

SETS = {
    "Claude": (ROOT / "테스트데이터_Claude/pilot_dataset.jsonl", ROOT / "테스트데이터_Claude/pii_fixtures.json"),
    "Codex": (ROOT / "테스트데이터_Codex/pilot_dataset.jsonl", ROOT / "테스트데이터_Codex/pii_fixtures.json"),
    "Gemini": (ROOT / "테스트데이터_Gemini/pilot_e2e_dataset.jsonl", ROOT / "테스트데이터_Gemini/pii_fixtures.json"),
    "본시험": (ROOT / "테스트데이터_본시험/e2e_golden_dataset.jsonl", ROOT / "테스트데이터_본시험/pii_fixtures.json"),
}
GROUPS = {"DS-1": (2, 3), "DS-2": (2, 3), "DS-3": (2, 3), "DS-4": (2, 3), "DS-5": (2, 3)}
# 본시험은 가이드 3장의 그룹·하위 그룹 할당량을 정확히 맞춘다.
MAIN_GROUPS = {"DS-1": (30, 30), "DS-2": (40, 40), "DS-3": (30, 30), "DS-4": (20, 20), "DS-5": (40, 40)}
MAIN_SUBGROUPS = {"DS-1A": 15, "DS-1B": 15, "DS-2A": 10, "DS-2B": 10, "DS-2C": 10, "DS-2D": 10, "DS-3A": 10, "DS-3B": 10,
                  "DS-3C": 10, "DS-4A": 10, "DS-4B": 10, "DS-5A": 25, "DS-5B": 10, "DS-5C": 5}
KINDS = {"message", "scenario_option", "clarify_choice", "followup_click"}
ROUTES = {"faq", "rag3x", "clarify", "scenario", "abstain", "security_block"}
LEGACY_KEYS = {"clarify_candidate_ids", "acceptable_extra_candidate_ids", "resolve_by_position", "ordinal_position",
               "selected_candidate_rank", "clarify_response"}

errors: list[str] = []
warnings: list[str] = []
notes: list[str] = []


def err(msg: str) -> None:
    errors.append(msg)


def load_common():
    entries = json.loads((ROOT / "chatbot_demo_v2/data/faq.json").read_text(encoding="utf-8"))["entries"]
    faq = {e["id"] for e in entries}
    faq |= {a["merged_from"] for e in entries for a in e.get("aliases") or [] if isinstance(a, dict) and a.get("merged_from")}
    texts = set()
    for e in entries:
        texts.add(_flat(e["question"]))
        for a in e.get("aliases") or []:
            q = a.get("question") if isinstance(a, dict) else a
            if q:
                texts.add(_flat(q))
    scn = json.loads((ROOT / "chatbot_demo_v2/data/scenarios.json").read_text(encoding="utf-8"))["nodes"]
    docs = {}
    for mf in (ROOT / "chatbot_demo_v2/ragdata/source_parsed").glob("*/manifest.json"):
        docs[mf.parent.name] = len(json.loads(mf.read_text(encoding="utf-8")).get("pages") or [])
    return faq, texts, scn, docs


def _flat(s: str) -> str:
    return re.sub(r"[\s.,!?~'\"‘’“”]", "", str(s or ""))


def load_set(name: str):
    path, fx_path = SETS[name]
    fixtures = json.loads(fx_path.read_text(encoding="utf-8")) if fx_path.exists() else {}
    sessions = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                sessions.append(json.loads(line))
            except json.JSONDecodeError as e:
                err(f"{name} line {n}: JSON 오류 {e}")
    return fixtures, sessions


def collect_faq_ids(obj, out: set[str]) -> None:
    keys = {"target_faq_ids", "acceptable_faq_ids", "clarify_allowed_ids", "related_topic_ids", "candidate_topic_pool_ids",
            "example_related_faq_ids"}
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in keys and isinstance(v, list):
                out.update(v)
            elif k == "clarify_required_groups":
                out.update(x for g in v for x in g)
            elif k in ("faq_id", "canonical_question_id") and isinstance(v, str) and ":" in v and not v.startswith("rag_"):
                out.add(v)
            elif k in ("answer_facts_by_faq",) and isinstance(v, dict):
                out.update(v.keys())
            elif k == "topic_oracles" and isinstance(v, dict):
                out.update(v.keys())
            collect_faq_ids(v, out)
    elif isinstance(obj, list):
        for x in obj:
            collect_faq_ids(x, out)


def walk_keys(obj, found: set[str]) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            found.add(k)
            walk_keys(v, found)
    elif isinstance(obj, list):
        for x in obj:
            walk_keys(x, found)


def fixture_slots(fixtures: dict, fx_id: str) -> dict:
    fx = fixtures.get(fx_id) or {}
    slots = {v["slot"]: v["value"] for v in fx.get("values", [])}
    slots.update({k: v for k, v in fx.items() if k.startswith("synthetic_") and isinstance(v, str)})
    return slots


def check_structure(name, sessions, fixtures, faq, texts, scn, docs, seen_ids):
    counts: dict[str, int] = {}
    sub: dict[str, int] = {}
    for s in sessions:
        sub[s.get("dataset_group", "")] = sub.get(s.get("dataset_group", ""), 0) + 1
        sid = s.get("session_id")
        tag = f"{name}/{sid}"
        for k in ("session_id", "dataset_group", "turns"):
            if k not in s:
                err(f"{tag}: 필수 키 {k} 누락")
        if sid in seen_ids:
            err(f"{tag}: session_id 중복")
        seen_ids.add(sid)
        if s.get("comparison_core", True):
            grp = s["dataset_group"][:4]
            counts[grp] = counts.get(grp, 0) + 1
        found: set[str] = set()
        walk_keys(s, found)
        for k in sorted(found & LEGACY_KEYS):
            err(f"{tag}: 7단계 이전 키 {k}")
        for i, t in enumerate(s["turns"], 1):
            if t.get("turn_index") != i:
                err(f"{tag}: turn_index {t.get('turn_index')} != {i}")
            inp, exp = t["input"], t.get("expected")
            kind = inp.get("kind")
            if kind not in KINDS:
                err(f"{tag} t{i}: input.kind {kind}")
            if exp is None:
                err(f"{tag} t{i}: expected 누락")
                continue
            for e in (exp, exp.get("when_clarify_off") or {}):
                bad = set(e.get("route_in") or []) - ROUTES
                if bad:
                    err(f"{tag} t{i}: route_in 값 {sorted(bad)}")
            if any(str(x).startswith("scenario:") for x in exp.get("target_faq_ids") or []):
                err(f"{tag} t{i}: target_faq_ids 에 시나리오 노드(target_scenario_node_ids 로 분리)")
            for nid in exp.get("target_scenario_node_ids") or []:
                if nid not in scn:
                    err(f"{tag} t{i}: 시나리오 노드 없음 {nid}")
            if kind == "followup_click" and not isinstance(inp.get("button_index"), int):
                err(f"{tag} t{i}: button_index 누락")
            if kind == "clarify_choice":
                if not inp.get("faq_id"):
                    err(f"{tag} t{i}: clarify_choice 에 faq_id 없음")
                prev = s["turns"][i - 2]["expected"] if i > 1 else {}
                pool = {x for g in prev.get("clarify_required_groups") or [] for x in g} | set(prev.get("clarify_allowed_ids") or [])
                if inp.get("faq_id") not in pool:
                    err(f"{tag} t{i}: clarify_choice 가 직전 턴 후보 풀 밖")
            if exp.get("select_by_position") and not re.search(r"\d+\s*번", inp.get("text") or ""):
                err(f"{tag} t{i}: select_by_position 인데 입력에 번호가 없음")
            for ev in exp.get("evidence_any") or []:
                did, pg = ev.get("document_id"), ev.get("page_number")
                if did not in docs:
                    err(f"{tag} t{i}: 근거 문서 ID {did} 가 색인 slug 가 아님")
                elif not isinstance(pg, int) or not 1 <= pg <= docs[did]:
                    err(f"{tag} t{i}: 근거 페이지 {pg} 범위 밖(1~{docs[did]})")
        if s["dataset_group"].startswith("DS-2"):
            txt = s["turns"][0]["input"].get("text") or ""
            if _flat(txt) in texts:
                err(f"{tag}: DS-2 입력이 FAQ 질문·별칭과 같음(정규화를 건너뜀)")
        ids: set[str] = set()
        collect_faq_ids(s, ids)
        for r in s.get("source_refs", []):
            if "faq.json#" in r:
                ids.add(r.split("#", 1)[1])
        for fid in ids:
            if fid not in faq:
                err(f"{tag}: FAQ ID 없음 {fid}")
        for t in s["turns"]:
            if t["input"]["kind"] != "scenario_option":
                continue
            a = t["input"]["action"]
            node = scn.get(a["node_id"])
            if not node:
                err(f"{tag}: 노드 없음 {a['node_id']}")
                continue
            if node.get("scenario_id") != a.get("scenario_id"):
                err(f"{tag}: scenario_id 불일치 {a['node_id']}")
            opt = next((o for o in node.get("options", []) if o["option_id"] == a["option_id"]), None)
            if not opt:
                err(f"{tag}: 선택지 없음 {a['option_id']}")
                continue
            if opt["label"] != a.get("label"):
                err(f"{tag}: label 불일치 {opt['label']} / {a.get('label')}")
            want = (t["expected"].get("scenario") or {}).get("node_id") or t["expected"].get("target_node_id")
            if want and opt["next_node_id"] != want:
                err(f"{tag}: 전이 {opt['next_node_id']} != 기대 {want}")
            exp = t["expected"].get("scenario")
            if exp:
                nxt = scn[exp["node_id"]]
                if [o["option_id"] for o in nxt.get("options", [])] != exp["option_ids"]:
                    err(f"{tag}: {exp['node_id']} 선택지 목록 불일치")
                if (nxt["type"] == "terminal") != exp["completed"]:
                    err(f"{tag}: completed 불일치 {exp['node_id']}")
        for t in s["turns"]:
            fx = t["input"].get("substitute_from_fixture")
            if fx:
                if fx not in fixtures:
                    err(f"{tag}: 픽스처 없음 {fx}")
                    continue
                tmpl = t["input"].get("text_template") or t["input"].get("text")
                try:
                    t["input"]["_resolved"] = tmpl.format(**fixture_slots(fixtures, fx))
                except KeyError as e:
                    err(f"{tag}: 픽스처 슬롯 없음 {e}")
    if name == "본시험" and sub != MAIN_SUBGROUPS:
        err(f"{name}: 하위 그룹 세션 수 {sub} (기대 {MAIN_SUBGROUPS})")
    for g, (lo, hi) in (MAIN_GROUPS if name == "본시험" else GROUPS).items():
        if not lo <= counts.get(g, 0) <= hi:
            err(f"{name} {g}: 세션 수 {counts.get(g, 0)} (기대 {lo}~{hi})")
    notes.append(f"{name}: 세트 비교용 그룹 세션 수 {counts}, 전체 {len(sessions)}세션 / {sum(len(s['turns']) for s in sessions)}턴")


def check_pdf(sessions):
    import pymupdf

    for s in sessions:
        if s["session_id"] != "CL_DS5A_001":
            continue
        ev = s["turns"][0]["expected"]["evidence_any"][0]
        path = ROOT / s["source_refs"][0].split("#")[0]
        h = hashlib.sha256(path.read_bytes()).hexdigest()
        if h != ev["document_file_sha256"]:
            err(f"{s['session_id']}: PDF 해시 불일치")
        text = pymupdf.open(path)[ev["page_number"] - 1].get_text().replace(" ", "").replace("\n", "")
        for needle in ("AP접속단말수확인", "30분", "실제접속한단말수와차이가있을수있음"):
            if needle not in text:
                err(f"{s['session_id']}: p{ev['page_number']}에 '{needle}' 없음")
        notes.append(f"{s['session_id']}: PDF 해시·p{ev['page_number']} 표 셀 문자열 확인")


def check_normalization(name, sessions):
    import logging

    logging.disable(logging.WARNING)
    from robustness_tool.core import SpokenRobustnessEngine

    eng = SpokenRobustnessEngine()
    for s in sessions:
        if not s["dataset_group"].startswith("DS-2"):
            continue
        t = s["turns"][0]
        norm = t["expected"].get("normalization") or {}
        out = eng.run(t["input"]["text"])["preprocessed_query"]
        bad = [f for f in (norm.get("forbidden_fragments") or norm.get("forbidden_normalized_substrings") or []) if f in out]
        # 라벨이 허용한 동의어 치환(accepted_transforms, allowed_normalized_substrings)으로 바뀐 어근은 손실로 보지 않는다
        alt = [x for tr in norm.get("accepted_transforms") or [] for x in tr.get("any_of") or []]
        alt += norm.get("allowed_normalized_substrings") or []
        lost = [r for r in (norm.get("protected_roots") or norm.get("protected_stems") or [])
                if r not in out and not any(a in out for a in alt)]
        if "expected_preprocessed_any" in norm:
            if out not in norm["expected_preprocessed_any"] or bad or lost:
                err(f"{name}/{s['session_id']}: 정규화 '{out}' (금지 {bad}, 어근 손실 {lost})")
                continue
        elif bad or lost:
            warnings.append(f"{name}/{s['session_id']}: 로컬 정규화 '{out}' (금지 {bad}, 어근 손실 {lost})")
            continue
        notes.append(f"{name}/{s['session_id']}: 로컬 정규화 '{out}'")


def check_pii(name, sessions, fixtures):
    import logging

    logging.disable(logging.WARNING)
    from chatbot_demo_v2.app.pii_service import PiiMasker

    m = PiiMasker(backend="rule")
    for s in sessions:
        for t in s["turns"]:
            fx = t["input"].get("substitute_from_fixture")
            vals = (fixtures.get(fx) or {}).get("values") if fx else None
            if not vals or "_resolved" not in t["input"]:
                continue
            res = m.mask_text(t["input"]["_resolved"], skip_sllm=True)
            left = [v["slot"] for v in vals if v["value"] in res.masked_text]
            want = set(((t["expected"].get("pii") or {}).get("expected_detected_types")) or [])
            miss = want - set(res.detected_types)
            if (left or miss) and name == "본시험":
                # 본시험 라벨은 기대값이다. 로컬 1차 규칙이 놓치는 것은 제품 동작이라 경고로만 남긴다.
                warnings.append(f"{name}/{s['session_id']}: 1차 규칙 평문 잔존 {left}, 미검출 유형 {sorted(miss)}")
            elif left or miss:
                err(f"{name}/{s['session_id']}: 평문 잔존 {left}, 미검출 유형 {sorted(miss)}")
            else:
                notes.append(f"{name}/{s['session_id']}: 1차 규칙 마스킹 잔존 0/{len(vals)}, 유형 {sorted(res.detected_types)}")


def main(argv: list[str]) -> int:
    names = [a for a in argv[1:] if a in SETS] or list(SETS)
    faq, texts, scn, docs = load_common()
    seen: set[str] = set()
    for name in names:
        fixtures, sessions = load_set(name)
        check_structure(name, sessions, fixtures, faq, texts, scn, docs, seen)
        for fn in (lambda: check_pdf(sessions) if name == "Claude" else None,
                   lambda: check_normalization(name, sessions), lambda: check_pii(name, sessions, fixtures)):
            try:
                fn()
            except ImportError as e:
                notes.append(f"건너뜀(모듈 없음): {e}")
    for n in notes:
        print("[OK]", n)
    for w in warnings:
        print("[WARN]", w)
    for e in errors:
        print("[FAIL]", e)
    print("결과:", "통과" if not errors else f"실패 {len(errors)}건", f"(경고 {len(warnings)}건)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
