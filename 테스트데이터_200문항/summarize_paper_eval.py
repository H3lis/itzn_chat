"""Summarize local evaluation runs without publishing question or answer text."""

import argparse
import hashlib
import json
from collections import Counter
from math import comb
from pathlib import Path
from statistics import median, quantiles
from xml.etree import ElementTree

from run_paper_eval import load_items


def read_rows(path):
    if not path.is_file():
        return []
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def successful(paths):
    result = {}
    for path in paths:
        for row in read_rows(path):
            if not row.get("error"):
                result.setdefault(row["id"], row)
    return result


def compare(before, after, key_before, key_after):
    outcomes = Counter((before[i][key_before], after[i][key_after]) for i in before.keys() & after.keys())
    wins, losses = outcomes[False, True], outcomes[True, False]
    n_discordant = wins + losses
    p = min(1.0, 2 * sum(comb(n_discordant, i) for i in range(min(wins, losses) + 1)) / 2**n_discordant)
    return (sum(outcomes.values()), outcomes[True, True] + losses, outcomes[True, True] + wins, wins, losses, p)


def percentile(values):
    if not values:
        return "—"
    p95 = quantiles(values, n=100, method="inclusive")[94] if len(values) > 1 else values[0]
    return f"{median(values):.2f} / {p95:.2f}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, required=True)
    parser.add_argument("--pytest", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--commit", default="8774f7f", help="Application/data revision used to run the evaluation")
    args = parser.parse_args()
    root = args.runs
    gold = {r["id"]: r for file in ("faq_colloquial_typo_100.jsonl", "manual_rag_100.jsonl") for r in load_items(file)}
    rank = successful([root / "rank.jsonl"])
    normalized_off = successful([root / "rank_no_normalization.jsonl"])
    routes = successful([root / "routes/decisions.jsonl"])
    graph = successful([*sorted(root.glob("rag_*/responses.jsonl")), root / "graph.jsonl"])
    grade = successful([root / "manual_judgments.jsonl"])
    lines = ["# 증강 데이터셋 성능 평가", "", "본시험은 FAQ 변형 100문항과 매뉴얼 질의 100문항, 총 200문항으로 구성했다.",
             f"평가 대상 커밋은 `{args.commit}`이다. FAQ는 서로 다른 100개 ID를 사용했으며, RAG는 운영 자료 10종을 사용했다.",
             "FAQ 세부 구성은 구어체 34, 오타 24, 동의어·은어 22, 복합 20문항이다. 매뉴얼 세부 구성은 표·수치·규격 44, 본문·절차 32, 화면·도표 24문항이다.",
             "로컬 EmbeddingGemma와 GCP BGE 리랭커를 사용했다. 응답 생성에는 프로젝트의 Gemini 구성을 사용했다.",
             "웹 검색과 되묻기는 기본 비교에서 껐다. 검색 순위 비교는 두 조건에 동일한 질문과 후보 색인을 사용했다.", "",
             "## 검색 및 매칭", "", "| 지표 | 유효쌍 | 기준 | 적용 후 | 적용 후만 성공 | 기준만 성공 | McNemar p |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for label, prefix, before, a, b in [
        ("FAQ 재순위화 Hit@1", "FAQ", rank, "dense_hit1", "reranked_hit1"),
        ("RAG 재순위화 Page_Hit@3", "RAG", rank, "hybrid_hit3", "reranked_hit3"),
        ("정규화 적용 FAQ Hit@1", "FAQ", normalized_off, "reranked_hit1", "reranked_hit1"),
        ("정규화 적용 Page_Hit@3", "RAG", normalized_off, "reranked_hit3", "reranked_hit3"),
    ]:
        n, old, new, wins, losses, p = compare({i: x for i, x in before.items() if i.startswith(prefix)}, rank, a, b)
        if n:
            lines.append(f"| {label} | {n} | {old}/{n} | {new}/{n} | {wins} | {losses} | {p:.4f} |")
    lines += ["", "매뉴얼 기준 구성은 동일 청크 색인의 하이브리드 검색이다. 이전 RAG 세대의 별도 실험값도 해당 세대의 설정과 표본에 귀속된다.",
              "페이지는 문서 ID와 PDF 쪽 번호 쌍으로 중복 제거하고 상위 3개에서 채점했다.", "",
              "## 실제 경로 및 답변", "", "| 실험 | 통과 또는 관측 |", "| --- | --- |"]
    for label, prefix in (("FAQ", "FAQ"), ("매뉴얼", "RAG")):
        decisions = [r for i, r in routes.items() if i.startswith(prefix)]
        rendered = [r for i, r in graph.items() if i.startswith(prefix)]
        if label == "FAQ":
            correct = sum(r.get("faq_id") == gold[r["id"]]["expected_faq_id"] for r in decisions)
            lines.append(f"| 올바른 FAQ 자동 채택 | {correct}/{len(decisions)} |")
        else:
            lines.append(f"| 매뉴얼 질의의 RAG 진입 | {sum(r.get('route') == 'rag3x' for r in decisions)}/{len(decisions)} |")
            lines.append(f"| 기대 문서·페이지 인용 | {sum(r.get('citation_hit') is True for r in rendered)}/{len(rendered)} |")
        counts = ", ".join(f"{k} {v}" for k, v in sorted(Counter(r.get("route") or "unknown" for r in rendered).items()))
        lines.append(f"| {label} 최종 응답 기록 | {len(rendered)}/100 ({counts}) |")
    lines.append(f"| 매뉴얼 최종 응답 적합 | {sum(r['correct'] for r in grade.values())}/{len(grade)} (Gemini 보조 판정) |")

    lines += ["", "## 수치 대조", "", "| 평가 | 문항 | 판독 대상 수치 중 오독 | 필수 수치 누락 | 재검토 슬롯 |", "| --- | ---: | ---: | ---: | ---: |"]
    audit = json.loads(Path(__file__).with_name("numeric_slot_review.json").read_text(encoding="utf-8"))
    numeric_result = root / "numeric_slots.jsonl"
    audited = numeric_result.is_file() and hashlib.sha256(numeric_result.read_bytes()).hexdigest() == audit["source_sha256"]
    for name, filename, arm in (("최종 사용자 응답", "numeric_slots.jsonl", None),
                                ("검증 전 초안", "paired_judge.jsonl", "draft"),
                                ("검증 후 RAG 응답", "paired_judge.jsonl", "answer")):
        rows = successful([root / filename])
        if not rows:
            continue
        counts = Counter()
        for row in rows.values():
            overrides = audit["overrides"].get(row["id"], {}) if audited and not arm else {}
            for index, slot in enumerate(row["slots"]):
                status = overrides.get(str(index), (slot[arm] if arm else slot)["status"])
                if status != "excluded":
                    counts[status] += 1
        claimed = counts["correct"] + counts["wrong"]
        lines.append(f"| {name} | {len(rows)} | {counts['wrong']}/{claimed} | {counts['missing']}/{sum(counts.values())} | {counts['review']} |")
    lines += ["", "수치와 적합성은 자동 보조 판정이다. 수치 오독에 포함한 주장은 실제 답변에 인용이 존재하는지 확인했다.",
              "최종 사용자 응답의 재검토 슬롯은 해당 실행의 원문·정답을 대조해 분류하고 비수치 항목을 제외했다." if audited else "", ""]
    if audited:
        lines += ["RAG_M_005에서는 정답 페이지를 인용했으나 같은 페이지의 다른 요금 항목을 기본서비스 요금으로 제시했다. 수치 3건의 오독이 이 한 문항에서 발생했다.", ""]
    drafts = successful(sorted(root.glob("pairs_*/pairs.jsonl")))
    if drafts:
        unchanged = sum(r.get("draft") == r.get("answer") for r in drafts.values())
        lines += [f"동일 서브그래프 실행에서 검증 전 초안과 검증 후 답변이 일치한 문항은 {unchanged}/{len(drafts)}건이다.",
                  "수치 쌍대 채점에서는 RAG_M_057에 요구되는 수치 사실이 없어 제외했다. 재검토 슬롯은 확정 오독 분모에서 제외했다.", ""]

    lines += ["## SSE 응답 시간", "", "| 구성 | 정상 종결/실행 | 첫 표시 응답 P50/P95(초) | 완료 P50/P95(초) |", "| --- | ---: | ---: | ---: |"]
    timing = {}
    for path in sorted(root.glob("latency/repeat_*/timing.jsonl")):
        for r in read_rows(path):
            timing[(r["id"], r["repeat"], r["arm"])] = r
    for arm in ("before_reconstructed", "current"):
        rows = [r for r in timing.values() if r["arm"] == arm]
        final = [r for r in rows if r.get("event") == "final"]
        lines.append(f"| {arm} | {len(final)}/{len(rows)} | "
                     f"{percentile([r['first_response_s'] for r in final if r.get('first_response_s') is not None])} | "
                     f"{percentile([r['completed_s'] for r in final])} |")
    pairs = [(r, timing.get((r["id"], r["repeat"], "current"))) for r in timing.values()
             if r["arm"] == "before_reconstructed"]
    differences = [a["completed_s"] - b["completed_s"] for a, b in pairs
                   if b and a.get("event") == b.get("event") == "final"]
    if differences:
        lines.append(f"\n정상 완료 {len(differences)}쌍에서 구성 변경에 따른 완료 시간 차이 중앙값은 {median(differences):.2f}초였다.")
    expected_timing_rows = 300
    if len(timing) < expected_timing_rows:
        lines.append(f"\n현재 {len(timing)}/{expected_timing_rows}회가 기록되어 지연 수치는 중간 집계다.")
    protocol = "매뉴얼 30문항을 구성당 5회씩 실행했다." if len(timing) == expected_timing_rows else "목표는 매뉴얼 30문항을 구성당 5회씩 실행하는 것이다."
    lines += ["", protocol + " 기준은 현재 코드에서 Gemini 최소 간격을 3.2초로 되돌리고 FAQ 점수 캐시를 끈 재구성이다.",
              "현재 조건은 0.5초와 턴 내 점수 재사용이다. 루프백 SSE를 사용했으며 반복 그룹은 병렬 실행했다."]

    lines += ["", "## 회귀와 오프라인 검증", ""]
    for mode in ("false", "true"):
        files = sorted(root.glob(f"golden_clarify_{mode}/eval_*.json"))
        if files:
            data = json.loads(files[-1].read_text(encoding="utf-8"))
            rows = data.get("rows") or data.get("results") or []
            ambiguous = [r for r in rows if r["id"].startswith("ambig_")]
            out_of_scope = [r for r in rows if r["id"].startswith("oos_")]
            lines.append(f"- 기존 골든셋 되묻기 {mode} 조건에서 모호 질의 되묻기 "
                         f"{sum(r.get('route') == 'clarify' for r in ambiguous)}/{len(ambiguous)}, "
                         f"범위 밖 질의 보류 {sum(r.get('route') == 'abstain' for r in out_of_scope)}/{len(out_of_scope)}.")
    browser = root / "browser_paths_final.json"
    if browser.is_file():
        for mode, rows in json.loads(browser.read_text(encoding="utf-8")).items():
            lines.append(f"- 오프라인 브라우저 {mode} 종단 도달 {sum(row['terminal'] for row in rows)}/{len(rows)}.")
    service_check = root / "offline/offline_service_checks.json"
    if service_check.is_file():
        service = json.loads(service_check.read_text(encoding="utf-8"))
        history = list(service["history_service"].values())
        lines.append(f"- 격리 이력 시험에서 예상 행 확인 {sum(r.get('row') is True for r in history)}/{len(history)}, "
                     f"합성 개인정보 평문 잔존 {sum(r.get('leak_count', 0) for r in history)}건.")
    suites = []
    for path in args.pytest.glob("*.xml"):
        suites.extend(ElementTree.parse(path).getroot().findall("testsuite"))
    totals = {key: sum(int(s.attrib[key]) for s in suites) for key in ("tests", "failures", "errors", "skipped")}
    passed = totals["tests"] - totals["failures"] - totals["errors"] - totals["skipped"]
    lines.append(f"- pytest 보고 완료 묶음 {len(suites)}개, {totals['tests']}건, 통과 {passed}건, 실패 {totals['failures']}건, 오류 {totals['errors']}건, 건너뜀 {totals['skipped']}건.")
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
