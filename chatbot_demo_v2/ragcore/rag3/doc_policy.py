# -*- coding: utf-8 -*-
"""근거 문서 정책: 배경 문서와 다른 사용자용 쪽의 검색 점수를 낮춘다 (chatbot_demo_v2, 2026-12-09).

왜
  - WEISS 컨설팅 완료보고서·현황분석서는 '개선(안)'·현황이다. 현재 사용법처럼 안내되면 틀린다
    (예: 이용관리 로그인 비밀번호 "8~12자" — 현재 매뉴얼은 10자 이상).
  - 이용관리 매뉴얼은 이용기관(학교)·통신사업자·관리자 설명이 거의 같은 문장으로 세 번 나온다.
    학교 질문에 "통신사업자 홈화면" 안내가 섞였다.

어떻게
  - chatbot_demo_v2/data/doc_policy.json 에 문서별 종류(kind)와 쪽 범위별 대상(audience)을 적는다.
    키는 문서 파일명이다(문서 slug 는 PC·서버마다 다를 수 있다).
  - 리랭크 직후 청크 점수에 가중치를 곱한다. 질문에 해당 대상·주제를 가리키는 말이 있으면 1.0 이다.
  - 정책에 없는 문서·쪽은 1.0(지금과 같다). 파일이 없으면 꺼진다.
  - **기본은 꺼짐**이다(2026-12-09 시험 단계). DOC_POLICY_ENABLED=true 일 때만 동작한다.
"""
from __future__ import annotations

import json
import logging
import os
import re
from pathlib import Path
from typing import Any

logger = logging.getLogger(__name__)

_PKG_ROOT = Path(__file__).resolve().parents[2]          # chatbot_demo_v2/
_cache: dict[str, Any] = {"key": None, "policy": None}


def _policy_path() -> Path:
    explicit = os.environ.get("DOC_POLICY_PATH")
    if explicit:
        return Path(explicit)
    data_dir = os.environ.get("DEMO_DATA_DIR")
    if data_dir and (Path(data_dir) / "doc_policy.json").is_file():
        return Path(data_dir) / "doc_policy.json"
    return _PKG_ROOT / "data" / "doc_policy.json"


def enabled() -> bool:
    return os.environ.get("DOC_POLICY_ENABLED", "false").strip().lower() in ("true", "1", "yes", "on")


def load_policy() -> dict | None:
    """정책 파일을 읽는다(수정 시각이 바뀌면 다시 읽음). 없거나 깨졌으면 None."""
    path = _policy_path()
    try:
        key = (str(path), path.stat().st_mtime_ns)
    except OSError:
        return None
    if _cache["key"] == key:
        return _cache["policy"]
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
        raw["_triggers"] = {k: re.compile(v) for k, v in (raw.get("triggers") or {}).items()}
    except Exception as exc:  # noqa: BLE001 — 정책 오류로 검색이 멈추면 안 된다
        logger.warning("doc_policy.json 읽기 실패(%s) — 정책 없이 검색합니다", exc)
        raw = None
    _cache.update(key=key, policy=raw)
    return raw


def _labels(policy: dict, document_name: str, page: int | None) -> list[str]:
    """문서·쪽에 붙은 라벨(kind, audience)."""
    doc = (policy.get("documents") or {}).get(document_name)
    if not doc:
        return []
    out = []
    if doc.get("kind"):
        out.append(doc["kind"])
    audience = doc.get("audience")
    for rng in doc.get("pages") or []:
        if page is not None and int(rng.get("from", 0)) <= int(page) <= int(rng.get("to", 10 ** 6)):
            audience = rng.get("audience") or audience
            break
    if audience:
        out.append(audience)
    return out


def weight_for(question: str, document_name: str, page: int | None, policy: dict | None = None) -> tuple[float, str]:
    """(가중치, 사유). 정책이 꺼져 있거나 해당 없으면 (1.0, "")."""
    if not enabled():
        return 1.0, ""
    policy = policy if policy is not None else load_policy()
    if not policy:
        return 1.0, ""
    weights = policy.get("weights") or {}
    triggers = policy.get("_triggers") or {}
    w, why = 1.0, []
    for label in _labels(policy, document_name or "", page):
        if label not in weights:
            continue
        trig = triggers.get(label)
        if trig is not None and trig.search(question or ""):
            continue                                      # 질문이 그 대상·주제를 직접 가리킴
        w *= float(weights[label])
        why.append(f"{label}×{weights[label]}")
    return w, ", ".join(why)
