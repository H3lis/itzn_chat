# -*- coding: utf-8 -*-
"""테스트 격리: 실제 DB·.env·검색 색인 대신 세션 임시 폴더를 쓰게 한다 (2026-12-01).

예전에는 pytest 가 data/chat_history.db, audit_log.db, .env, ragdata/index, runtime/reports 를 그대로 썼다.
conftest 가 다른 모듈을 import 하기 **전에** install() 을 불러야 한다(load_settings 를 이름으로 import 하므로).

1) 경로 전환: load_settings / load_config 가 기본 경로 대신 임시 사본을 가리킨다.
2) 차단: 실제 경로에 쓰려 하면 예외를 내고 기록한다(앱이 예외를 삼켜도 세션은 실패 처리).
3) 확인: 파이썬 밖(chroma 네이티브)에서 쓴 경우를 잡기 위해 세션 전후의 파일 상태를 비교한다.
"""
from __future__ import annotations

import functools
import importlib
import os
import shutil
import sys
import tempfile
from pathlib import Path

PKG = Path(__file__).resolve().parents[1]
_PROTECTED = [PKG / "data", PKG / "ragdata", PKG / "raw_data", PKG / "runtime" / "reports", PKG / ".env"]
_PREFIXES = tuple(os.path.normcase(str(p)) for p in _PROTECTED)

violations: list[str] = []
_before: dict[str, tuple] = {}
_sandbox: Path | None = None
_active = False


class RealDataWriteError(RuntimeError):
    """테스트가 실제 데이터 경로에 쓰려 했다."""


def _is_protected(path) -> bool:
    if not isinstance(path, (str, bytes, os.PathLike)):
        return False
    try:
        p = os.path.normcase(os.path.abspath(os.fsdecode(path)))
    except (ValueError, TypeError):
        return False
    return any(p == x or p.startswith(x + os.sep) for x in _PREFIXES)


def _block(event: str, path) -> None:
    violations.append(f"{event}: {os.fsdecode(path)}")
    raise RealDataWriteError(f"테스트가 실제 데이터에 쓰려 했습니다({event}): {os.fsdecode(path)}")


def _audit(event: str, args: tuple) -> None:
    if not _active:
        return
    if event == "open":
        path, mode, flags = args
        if isinstance(mode, str):
            writing = any(c in mode for c in "wax+")
        else:
            writing = isinstance(flags, int) and bool(
                flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND))
        if writing and _is_protected(path):
            _block(event, path)
    elif event == "sqlite3.connect":
        raw = os.fsdecode(args[0]) if isinstance(args[0], (str, bytes, os.PathLike)) else ""
        path = raw[5:].split("?")[0] if raw.startswith("file:") else raw
        if path and path != ":memory:" and "mode=ro" not in raw and _is_protected(path):
            _block(event, path)
    elif event in ("os.remove", "os.rmdir", "os.truncate", "shutil.rmtree"):
        if _is_protected(args[0]):
            _block(event, args[0])
    elif event == "os.rename":
        for p in args[:2]:
            if _is_protected(p):
                _block(event, p)


def _snapshot() -> dict[str, tuple]:
    """네이티브 코드가 쓸 수 있는 파일의 크기·수정시각. (DB 는 실행 중인 서버가 바꿀 수 있어 제외)"""
    files = [PKG / ".env", PKG / "ragdata" / "document_metadata.json"]
    for d in (PKG / "ragdata" / "index", PKG / "ragdata" / "source_parsed"):
        if d.is_dir():
            files += [f for f in d.rglob("*") if f.is_file()]
    return {str(f): (f.stat().st_size, f.stat().st_mtime_ns) for f in files if f.exists()}


def _remap(value):
    """실제 ragdata/runtime 아래 경로를 임시 사본 경로로 바꾼다."""
    if isinstance(value, Path):
        for name in ("ragdata", "runtime"):
            try:
                rel = value.resolve().relative_to(PKG / name)
            except ValueError:
                continue
            return _sandbox / name / rel
    return value


def _wrap_load_settings(mod) -> None:
    original = mod.load_settings
    paths = {
        "DEMO_DATA_DIR": str(_sandbox / "data"),
        "RAGDATA_DIR": str(_sandbox / "ragdata"),
        "DEMO_EVIDENCE_DIR": str(_sandbox / "runtime" / "evidence"),
    }
    os.environ.update(paths)

    @functools.wraps(original)
    def load_settings(env=None):
        return original(env) if env is None else original({**paths, **env})

    mod.load_settings = load_settings


def _wrap_load_config(module_name: str) -> None:
    mod = importlib.import_module(module_name)
    original = mod.load_config

    @functools.wraps(original)
    def load_config(*args, **kwargs):
        cfg = original(*args, **kwargs)
        for attr in ("index_dir", "source_parsed_dir", "output_dir", "cache_dir"):
            setattr(cfg, attr, _remap(getattr(cfg, attr)))
        return cfg

    mod.load_config = load_config


def _wrap_reindex_runner() -> None:
    admin = importlib.import_module("chatbot_demo_v2.app.admin_service")
    for cls in vars(admin).values():
        if not (isinstance(cls, type) and cls.__module__ == admin.__name__ and "Reindex" in cls.__name__):
            continue
        original = cls.__init__

        @functools.wraps(original)
        def __init__(self, *args, _original=original, **kwargs):
            _original(self, *args, **kwargs)
            if hasattr(self, "live_reports_dir"):
                self.live_reports_dir = _sandbox / "runtime" / "reports"
                self.live_log_file = self.live_reports_dir / "reindex_live.log"
                self.live_status_file = self.live_reports_dir / "reindex_status.json"

        cls.__init__ = __init__


def _wrap_reindex_script() -> None:
    """관리자 재색인 API 테스트가 백그라운드로 돌리는 scripts.reindex 의 로그 경로."""
    mod = importlib.import_module("chatbot_demo_v2.scripts.reindex")
    mod.LIVE_REPORTS_DIR = _sandbox / "runtime" / "reports"
    mod.LIVE_LOG_FILE = mod.LIVE_REPORTS_DIR / "reindex_live.log"
    mod.LIVE_STATUS_FILE = mod.LIVE_REPORTS_DIR / "reindex_status.json"


def _wrap_env_writer() -> None:
    """.env 쓰기: 테스트가 경로를 따로 지정하지 않았을 때만 임시 파일로 돌린다."""
    api = importlib.import_module("chatbot_demo_v2.app.api")
    settings_mod = importlib.import_module("chatbot_demo_v2.config.settings")
    original = api._update_env_file
    real_env = PKG / ".env"

    @functools.wraps(original)
    def _update_env_file(key, val):
        if Path(api.ENV_FILE_PATH) != real_env or settings_mod.PKG_ROOT != PKG:
            return original(key, val)
        api.ENV_FILE_PATH = _sandbox / ".env"
        try:
            return original(key, val)
        finally:
            api.ENV_FILE_PATH = real_env

    api._update_env_file = _update_env_file


def install() -> Path:
    global _sandbox, _active
    if _sandbox is not None:
        return _sandbox
    _sandbox = Path(tempfile.mkdtemp(prefix="chatbot_tests_"))
    shutil.copytree(PKG / "data", _sandbox / "data", ignore=shutil.ignore_patterns("*.db*"))
    (_sandbox / "ragdata").mkdir()
    for name in ("index", "source_parsed", "parsed_v25"):
        if (PKG / "ragdata" / name).is_dir():
            shutil.copytree(PKG / "ragdata" / name, _sandbox / "ragdata" / name)
    if (PKG / "ragdata" / "document_metadata.json").is_file():
        shutil.copy2(PKG / "ragdata" / "document_metadata.json", _sandbox / "ragdata")
    for name in ("evidence", "reports", "rag_outputs", "rag_cache"):
        (_sandbox / "runtime" / name).mkdir(parents=True)
    (_sandbox / ".env").write_text("", encoding="utf-8")
    _before.update(_snapshot())

    _wrap_load_settings(importlib.import_module("chatbot_demo_v2.config.settings"))
    root = str(PKG / "ragcore")
    if root not in sys.path:
        sys.path.insert(0, root)
    for name in ("chatbot_demo_v2.ragcore.rag3.config", "rag3.config"):
        _wrap_load_config(name)
    _wrap_reindex_runner()
    _wrap_reindex_script()
    _wrap_env_writer()

    sys.addaudithook(_audit)
    _active = True
    return _sandbox


def finish() -> list[str]:
    """격리 위반 목록을 돌려주고 임시 폴더를 지운다. (남은 백그라운드 스레드가 있을 수 있어 차단은 유지한다)"""
    out = list(violations)
    after = _snapshot()
    out += [f"changed: {f}" for f in sorted(set(_before) | set(after)) if _before.get(f) != after.get(f)]
    if _sandbox is not None:
        shutil.rmtree(_sandbox, ignore_errors=True)
    return out
