# -*- coding: utf-8 -*-
"""테스트가 실제 DB·.env·검색 색인을 쓰지 못하는지 (2026-12-01)."""
from __future__ import annotations

import os
import sqlite3

import pytest

from chatbot_demo_v2.config.settings import load_settings
from chatbot_demo_v2.ragcore.rag3.config import load_config
from chatbot_demo_v2.tests import _isolation as iso


@pytest.fixture
def expect_violation():
    """의도한 위반은 세션 보고에서 뺀다."""
    n = len(iso.violations)
    yield
    del iso.violations[n:]


@pytest.mark.parametrize("env", [None, {}, {"CLARIFY_ENABLED": "true"}])
def test_설정_경로는_임시_폴더다(env):
    s = load_settings() if env is None else load_settings(env=env)
    for p in (s.data_dir, s.ragdata_dir, s.evidence_root):
        assert not iso._is_protected(p) and str(p).startswith(str(iso._sandbox))
    assert (s.data_dir / "faq.json").is_file() and not list(s.data_dir.glob("*.bak*"))


def test_색인_경로는_임시_폴더다():
    cfg = load_config()
    for p in (cfg.index_dir, cfg.source_parsed_dir, cfg.output_dir, cfg.cache_dir):
        assert str(p).startswith(str(iso._sandbox))


@pytest.mark.parametrize("action", [
    lambda: sqlite3.connect(str(iso.PKG / "data" / "chat_history.db")),
    lambda: open(iso.PKG / "data" / "isolation_probe.txt", "w", encoding="utf-8"),
    lambda: open(iso.PKG / ".env", "a", encoding="utf-8"),
    lambda: os.open(iso.PKG / "ragdata" / "isolation_probe.txt", os.O_WRONLY | os.O_CREAT),
    lambda: os.remove(iso.PKG / "data" / "isolation_probe.txt"),
    lambda: os.replace(iso.PKG / "data" / "isolation_probe.txt", iso.PKG / "data" / "isolation_probe2.txt"),
])
def test_실제_경로에_쓰면_막힌다(action, expect_violation):
    with pytest.raises(iso.RealDataWriteError):
        action()
    assert not (iso.PKG / "data" / "isolation_probe.txt").exists()


def test_읽기는_막지_않는다():
    with open(iso.PKG / "data" / "faq.json", encoding="utf-8") as f:
        assert f.read(1) == "{"
