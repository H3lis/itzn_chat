"""RAG 문서 관리 및 사전 청킹/재색인 파이프라인 관리 서비스.

1. DocumentManager: raw_data/documents 내 문서 목록 조회, 업로드, 삭제, 메타데이터 관리.
2. ReindexRunner: 백그라운드 재색인 실행, 5단계 진행률 및 실시간 로그 버퍼링, SSE 스트리밍, 어댑터 핫리로드.
"""
from __future__ import annotations

import asyncio
import io
import json
import logging
import os
import queue
import re
import shutil
import sys
import threading
import time
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Generator, Optional

from fastapi import UploadFile

from ..config.settings import Settings
from ..rag.adapter_util import prepare_ragcore_imports
from ..ragcore.rag3.utils import doc_slug
from .time_util import now_kst, now_kst_str, now_kst_time_str

logger = logging.getLogger("chatbot_demo_v2.admin")


def _nfc(s: Any) -> str:
    """NFC 유니코드 정규화 (NFD 분리 자모 및 공백/슬래시 통일)."""
    return unicodedata.normalize("NFC", str(s or "").strip())


def _format_size(size_bytes: int) -> str:
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.1f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.1f} MB"
    return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"


class DocumentManager:
    """RAG 원본 문서(raw_data/documents) 파일 관리."""

    def __init__(self, settings: Settings, rag_adapter=None, metadata_manager=None):
        self.settings = settings
        self.rag_adapter = rag_adapter
        self.metadata_manager = metadata_manager
        self.docs_dir = Path(settings.raw_data_dir) / "documents" if hasattr(settings, "raw_data_dir") else (
            Path(settings.project_root) / "chatbot_demo_v2" / "raw_data" / "documents"
        )
        if not self.docs_dir.is_dir():
            # 폴백
            self.docs_dir = Path(__file__).resolve().parents[1] / "raw_data" / "documents"
        self.docs_dir.mkdir(parents=True, exist_ok=True)
        self.parsed_dir = Path(settings.ragdata_dir) / "source_parsed"

    def _get_rag_config(self):
        """설정의 ragdata_dir 및 docs_dir 경로가 강제 반영된 ragcore Config 인스턴스 반환."""
        prepare_ragcore_imports(self.settings)
        from ..ragcore.rag3.config import load_config
        overrides = {
            "documents_dir": str(self.docs_dir.resolve()),
            "index_dir": str((Path(self.settings.ragdata_dir) / "index").resolve()),
            "source_parsed_dir": str((Path(self.settings.ragdata_dir) / "source_parsed").resolve()),
        }
        # 단일 문서 재색인도 전체 색인(reindex.py)과 같은 카탈로그를 써야 청크 앞
        # 분류·범위·키워드 접두어가 유지된다. 없으면 빠진 채로 색인돼 검색 순위가 떨어진다.
        catalog = getattr(self.settings, "raw_catalog_path", None)
        if catalog is not None and Path(catalog).is_file():
            overrides["catalog_excel_path"] = str(Path(catalog).resolve())
        cfg = load_config(str(self.settings.ragcore_config), overrides=overrides)
        cfg.ensure_dirs()
        return cfg

    def _get_indexed_signatures(self) -> tuple[set[str], set[str], set[str]]:
        """활성 인덱스(page_store.json 및 flat_chunk docs.json)에서 색인된 문서의 식별자(name, rel_path, slug) 집합 반환."""
        indexed_names: set[str] = set()
        indexed_paths: set[str] = set()
        indexed_slugs: set[str] = set()

        index_dir = Path(self.settings.ragdata_dir) / "index"
        if not index_dir.is_dir():
            return indexed_names, indexed_paths, indexed_slugs

        def _add_sigs(name_val: str | None, path_val: str | None, slug_val: str | None):
            if name_val:
                clean_n = _nfc(name_val)
                indexed_names.add(name_val)
                indexed_names.add(clean_n)
                indexed_slugs.add(doc_slug(clean_n))
            if path_val:
                norm_p = path_val.replace("\\\\", "/").replace("\\", "/").lstrip("/")
                clean_p = _nfc(norm_p)
                indexed_paths.add(norm_p)
                indexed_paths.add(clean_p)
                indexed_names.add(Path(norm_p).name)
                indexed_names.add(_nfc(Path(clean_p).name))
                indexed_slugs.add(doc_slug(clean_p))
            if slug_val:
                clean_s = _nfc(slug_val)
                indexed_slugs.add(slug_val)
                indexed_slugs.add(clean_s)

        # 1. page_store.json 분석
        page_store = index_dir / "page_store.json"
        if page_store.is_file():
            try:
                pdata = json.loads(page_store.read_text(encoding="utf-8"))
                for k, v in pdata.items():
                    if "_p" in k:
                        s_part = k.rsplit("_p", 1)[0]
                        indexed_slugs.add(s_part)
                        indexed_slugs.add(_nfc(s_part))
                    if isinstance(v, dict):
                        m = v.get("meta") or {}
                        _add_sigs(m.get("document_name"), m.get("file_path"), m.get("doc_slug"))
            except Exception as e:
                logger.debug("page_store.json 색인 정보 로드 실패: %s", e)

        # 2. flat_chunk/*/docs.json 또는 chunks.json 분석
        for f in index_dir.glob("flat_chunk/*/docs.json"):
            try:
                ddata = json.loads(f.read_text(encoding="utf-8"))
                if isinstance(ddata, dict):
                    for k in ddata.keys():
                        if "_p" in k:
                            s_part = k.rsplit("_p", 1)[0]
                            indexed_slugs.add(s_part)
                            indexed_slugs.add(_nfc(s_part))
                elif isinstance(ddata, list):
                    for item in ddata:
                        if isinstance(item, dict):
                            _add_sigs(item.get("doc_name"), item.get("source_path"), item.get("doc_slug"))
            except Exception as e:
                logger.debug("flat_chunk docs.json 색인 정보 로드 실패: %s", e)

        return indexed_names, indexed_paths, indexed_slugs

    def list_documents(self) -> list[dict[str, Any]]:
        """문서 폴더 내 모든 파일 목록 및 메타데이터 반환."""
        items: list[dict[str, Any]] = []
        if not self.docs_dir.exists():
            return items

        indexed_names, indexed_paths, indexed_slugs = self._get_indexed_signatures()

        for p in self.docs_dir.rglob("*"):
            if not p.is_file():
                continue
            # 숨김 파일 / 임시 파일 제외
            if p.name.startswith(".") or p.name.startswith("~$"):
                continue

            rel_path = str(p.relative_to(self.docs_dir)).replace("\\", "/")
            stat = p.stat()
            size_bytes = stat.st_size
            mod_ts = stat.st_mtime
            create_ts = getattr(stat, "st_birthtime", None) or stat.st_ctime
            added_ts = create_ts if create_ts else mod_ts
            mod_time = datetime.fromtimestamp(mod_ts).strftime("%Y-%m-%d %H:%M:%S")
            created_time = datetime.fromtimestamp(create_ts).strftime("%Y-%m-%d %H:%M:%S") if create_ts else mod_time

            clean_name = _nfc(p.name)
            clean_rel = _nfc(rel_path)
            slug = doc_slug(clean_rel)
            name_slug = doc_slug(clean_name)
            manifest_path = self.parsed_dir / slug / "manifest.json"
            page_count = None
            is_parsed = False

            if manifest_path.is_file():
                try:
                    data = json.loads(manifest_path.read_text(encoding="utf-8"))
                    page_count = data.get("page_count", len(data.get("pages", [])))
                    is_parsed = True
                except Exception:
                    pass

            ext = p.suffix.lower()
            is_pdf = ext == ".pdf"
            supported_exts = {".pdf", ".docx", ".hwpx", ".hwp", ".xlsx", ".xls", ".csv", ".pptx", ".ppt", ".txt", ".md"}
            is_supported = ext in supported_exts
            is_indexed = (
                (p.name in indexed_names)
                or (clean_name in indexed_names)
                or (rel_path in indexed_paths)
                or (clean_rel in indexed_paths)
                or (slug in indexed_slugs)
                or (_nfc(slug) in indexed_slugs)
                or (name_slug in indexed_slugs)
                or (_nfc(name_slug) in indexed_slugs)
            )

            items.append({
                "name": p.name,
                "rel_path": rel_path,
                "folder": str(p.parent.relative_to(self.docs_dir)).replace("\\", "/") if p.parent != self.docs_dir else "",
                "size_bytes": size_bytes,
                "size_formatted": _format_size(size_bytes),
                "modified_at": mod_time,
                "created_at": created_time,
                "added_timestamp": added_ts,
                "is_pdf": is_pdf,
                "is_supported": is_supported,
                "extension": ext.lstrip("."),
                "doc_slug": slug,
                "is_parsed": is_parsed,
                "is_indexed": is_indexed,
                "page_count": page_count,
            })


        # 추가된 시점 기준 최신순 (최신 추가된 문서가 최상단에 위치) 정렬
        items.sort(key=lambda x: (x.get("added_timestamp") or 0, x.get("name", "")), reverse=True)
        return items

    def get_stats(self) -> dict[str, Any]:
        """문서 및 활성 색인 통계 반환."""
        docs = self.list_documents()
        total_docs = len(docs)
        total_pdf_docs = sum(1 for d in docs if d["is_pdf"])
        total_bytes = sum(d["size_bytes"] for d in docs)
        total_pages = sum(d["page_count"] for d in docs if d.get("page_count"))

        # 활성 인덱스 정보
        index_dir = Path(self.settings.ragdata_dir) / "index"
        index_exists = index_dir.is_dir()
        index_mod_time = None
        active_chunks = 0
        active_pages = 0

        if index_exists:
            try:
                stat = index_dir.stat()
                index_mod_time = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S")
                # flat chunk count
                flat_json = index_dir / "flat_chunk" / "ollama-embeddinggemma" / "chunks.json"
                if not flat_json.is_file():
                    # fallback
                    for f in index_dir.glob("flat_chunk/*/chunks.json"):
                        flat_json = f
                        break
                if flat_json.is_file():
                    data = json.loads(flat_json.read_text(encoding="utf-8"))
                    active_chunks = len(data)

                page_store = index_dir / "page_store.json"
                if page_store.is_file():
                    pdata = json.loads(page_store.read_text(encoding="utf-8"))
                    active_pages = len(pdata)
            except Exception:
                pass

        return {
            "total_documents": total_docs,
            "documents": total_docs,
            "total_pdf_documents": total_pdf_docs,
            "total_raw_size_formatted": _format_size(total_bytes),
            "raw_size_mb": round(total_bytes / (1024 * 1024), 2),
            "total_pages_approx": total_pages,
            "pages": total_pages,
            "index_exists": index_exists,
            "index_last_modified": index_mod_time,
            "index_time": index_mod_time,
            "active_chunks_count": active_chunks,
            "chunks": active_chunks,
            "active_pages_count": active_pages,
            "index_pages": active_pages,
            "embedding_backend": self.settings.rag_backend,
            "backend": self.settings.rag_backend,
        }

    async def save_uploaded_file(self, upload_file: UploadFile, subfolder: str = "") -> dict[str, Any]:
        """업로드된 파일을 문서 폴더에 저장 (NFC 유니코드 표준화 강제)."""
        raw_filename = os.path.basename(upload_file.filename or "uploaded.pdf")
        filename = _nfc(raw_filename)
        # 보안: 파일명 정제 (안전한 문자열 및 확장자 확인)
        safe_name = _nfc(re.sub(r'[\\/:*?"<>|]', '_', filename))
        if not safe_name.strip():
            safe_name = f"doc_{int(time.time())}.pdf"

        # 서브폴더 경로 검증 (Path Traversal 차단)
        target_dir = self.docs_dir
        if subfolder and subfolder.strip():
            safe_sub = os.path.normpath(subfolder).lstrip(r"\/").replace("..", "")
            target_dir = (self.docs_dir / safe_sub).resolve()
            if not str(target_dir).startswith(str(self.docs_dir.resolve())):
                target_dir = self.docs_dir

        target_dir.mkdir(parents=True, exist_ok=True)
        target_path = target_dir / safe_name

        content = await upload_file.read()
        target_path.write_bytes(content)

        stat = target_path.stat()
        rel_path = str(target_path.relative_to(self.docs_dir)).replace("\\", "/")

        return {
            "name": safe_name,
            "rel_path": rel_path,
            "size_bytes": stat.st_size,
            "size_formatted": _format_size(stat.st_size),
            "status": "saved",
        }

    def self_heal_unindexed_documents(self, runner=None) -> dict[str, Any]:
        """미색인 상태의 문서를 자동 감지하여 인덱스에 원자적으로 복원/보강 (Git pull/재시작 후 미색인 방지 자가 치유)."""
        def _log(text: str, stage: Optional[str] = None, progress: Optional[int] = None):
            logger.info(text)
            if runner and hasattr(runner, "_add_log"):
                runner._add_log(text, stage=stage, progress=progress)

        _log("📁 지원 포맷 문서 검사 및 미색인 대상 탐색 중...", stage="scan", progress=10)
        docs = self.list_documents()
        unindexed = [d for d in docs if not d.get("is_indexed") and d.get("is_supported")]
        if not unindexed:
            _log("ℹ️ 모든 지원 문서가 이미 정상 색인되어 있습니다. (미색인 대상 0건)", stage="ready", progress=100)
            return {"healed_count": 0, "healed_docs": [], "message": "모든 지원 문서가 이미 정상 색인되어 있습니다."}

        total_u = len(unindexed)
        names_str = ", ".join(d["name"] for d in unindexed)
        _log(f"🔍 미색인 대상 문서 {total_u}건 발견! 고속 복구 색인을 시작합니다. ({names_str})", stage="scan", progress=20)

        healed = []
        errors = []
        for idx, d in enumerate(unindexed, 1):
            rel = d["rel_path"]
            doc_name = d["name"]
            pct = 20 + int((idx / total_u) * 70)
            try:
                _log(f"⚡ [{idx}/{total_u}] '{doc_name}' 파싱 및 임베딩 파이프라인 가동 중...", stage="parse", progress=pct - 10)
                res = self.index_single_document(rel, run_vlm=False)
                chunks = res.get("chunks_added", 0)
                healed.append({"rel_path": rel, "name": doc_name, "chunks": chunks})
                _log(f"✅ [{idx}/{total_u}] '{doc_name}' 색인 복구 완료! (신규 청크 {chunks}개 적재)", stage="embed", progress=pct)
            except Exception as e:
                _log(f"❌ [{idx}/{total_u}] '{doc_name}' 복구 실패: {e}", stage="embed", progress=pct)
                errors.append({"rel_path": rel, "error": str(e)})

        _log(f"✨ 자가 치유 파이프라인 완료: 총 {len(healed)}건 성공, {len(errors)}건 실패", stage="ready", progress=100)
        return {
            "healed_count": len(healed),
            "healed_docs": healed,
            "errors": errors,
            "total_unindexed_found": total_u,
        }

    def index_single_document(self, rel_path: str, run_vlm: bool = False, force_parse: bool = False) -> dict[str, Any]:
        """단일 문서만 빠르게 파싱/임베딩하여 기존 인덱스에 원자적으로 Append/교체하고 핫리로드."""
        clean_rel = os.path.normpath(rel_path).lstrip(r"\/").replace("..", "")
        target = (self.docs_dir / clean_rel).resolve()
        if not str(target).startswith(str(self.docs_dir.resolve())) or not target.is_file():
            raise FileNotFoundError(f"문서 파일을 찾을 수 없습니다: {clean_rel}")

        t0 = time.monotonic()
        prepare_ragcore_imports(self.settings)
        from ..ragcore.rag3.models import get_backend
        from ..ragcore.rag3.add_doc import add_documents, invalidate_flat_cache

        rag_config = self._get_rag_config()
        rag_backend = get_backend(rag_config)

        # 단일 문서 추가/교체 실행
        summary = add_documents(rag_config, rag_backend, [clean_rel], run_vlm=run_vlm, force_parse=force_parse)
        invalidate_flat_cache()

        # 어댑터 인메모리 핫리로드
        adapter_reloaded = False
        if self.rag_adapter and hasattr(self.rag_adapter, "reload"):
            try:
                self.rag_adapter.reload()
                adapter_reloaded = True
                logger.info("[%s] RAG 어댑터 런타임 핫리로드 완료", clean_rel)
            except Exception as e:
                logger.warning("[%s] RAG 어댑터 핫리로드 경고: %s", clean_rel, e)

        doc_res = summary.get("results", [{}])[0]
        elapsed = round(time.monotonic() - t0, 1)

        return {
            "success": True,
            "document_name": doc_res.get("document_name", target.name),
            "doc_slug": doc_res.get("doc_slug", ""),
            "mode": doc_res.get("mode", "add"),
            "chunks_added": doc_res.get("chunks_added", 0),
            "chunks_removed_before": doc_res.get("chunks_removed_before", 0),
            "pages": doc_res.get("pages", 0),
            "total_chunks": summary.get("total_chunks", 0),
            "total_pages": summary.get("total_pages", 0),
            "adapter_reloaded": adapter_reloaded,
            "elapsed_seconds": elapsed,
        }

    def delete_document(self, rel_path: str) -> bool:
        """문서 파일, 관련 파싱 캐시, 및 활성 RAG 인덱스 청크/페이지 원자적 삭제."""
        # 보안: docs_dir 내부 경로인지 엄격 확인
        clean_rel = os.path.normpath(rel_path).lstrip(r"\/").replace("..", "")
        target = (self.docs_dir / clean_rel).resolve()
        if not str(target).startswith(str(self.docs_dir.resolve())):
            raise ValueError("잘못된 파일 경로입니다.")

        if not target.is_file():
            return False

        # Windows 환경 파일 핸들 해제 대기 및 삭제
        import gc, time
        deleted = False
        for _ in range(5):
            try:
                target.unlink()
                deleted = True
                break
            except PermissionError:
                gc.collect()
                time.sleep(0.05)
        if not deleted:
            target.unlink()

        # 파싱 캐시 정리
        slug = doc_slug(clean_rel)
        cache_dir = self.parsed_dir / slug
        if cache_dir.is_dir():
            try:
                shutil.rmtree(cache_dir)
            except Exception as e:
                logger.warning("파싱 캐시 삭제 실패 [%s]: %s", slug, e)

        # 활성 인덱스에서 청크/페이지 원자적 제거
        try:
            prepare_ragcore_imports(self.settings)
            from ..ragcore.rag3.models import get_backend
            from ..ragcore.rag3.add_doc import remove_document, invalidate_flat_cache

            rag_config = self._get_rag_config()
            rag_backend = get_backend(rag_config)
            remove_document(rag_config, rag_backend, slug)
            invalidate_flat_cache()

            if self.rag_adapter and hasattr(self.rag_adapter, "reload"):
                self.rag_adapter.reload()
            logger.info("[%s] 인덱스 청크 제거 및 핫리로드 완료", slug)
        except Exception as e:
            logger.info("[%s] 인덱스에서 문서 제거 건너뜀/실패 (색인 전 파일이거나 오류): %s", slug, e)

        # 메타데이터 카탈로그 정리
        if self.metadata_manager:
            try:
                self.metadata_manager.delete_metadata(clean_rel)
            except Exception as e:
                logger.debug("메타데이터 삭제 동기화 실패 [%s]: %s", clean_rel, e)

        return True

    def rename_document(self, old_rel_path: str, new_name: str) -> dict[str, Any]:
        """문서 파일 이름 변경 및 파싱 캐시 디렉터리, 메타데이터 카탈로그 동기화."""
        clean_old = os.path.normpath(old_rel_path).lstrip(r"\/").replace("..", "")
        old_target = (self.docs_dir / clean_old).resolve()
        if not str(old_target).startswith(str(self.docs_dir.resolve())) or not old_target.is_file():
            raise ValueError("수정할 대상 문서가 존재하지 않습니다.")

        clean_new_name = os.path.basename(new_name).strip()
        safe_new_name = re.sub(r'[\\/:*?"<>|]', '_', clean_new_name)
        if not safe_new_name:
            raise ValueError("유효하지 않은 새 파일명입니다.")
        # 확장자가 없으면 기존 확장자 보존
        if not Path(safe_new_name).suffix and old_target.suffix:
            safe_new_name += old_target.suffix

        new_target = old_target.parent / safe_new_name
        if new_target.resolve() != old_target and new_target.exists():
            raise ValueError("이미 동일한 이름의 파일이 존재합니다.")

        old_slug = doc_slug(clean_old)
        old_target.rename(new_target)

        new_rel_path = str(new_target.relative_to(self.docs_dir)).replace("\\", "/")
        new_slug = doc_slug(new_rel_path)

        # 파싱 캐시 디렉터리 동기화
        old_cache = self.parsed_dir / old_slug
        new_cache = self.parsed_dir / new_slug
        if old_cache.is_dir() and old_slug != new_slug:
            try:
                if new_cache.exists():
                    shutil.rmtree(new_cache)
                old_cache.rename(new_cache)
                logger.info("파싱 캐시 이름변경 완료 [%s -> %s]", old_slug, new_slug)
            except Exception as e:
                logger.warning("파싱 캐시 이름변경 실패 [%s -> %s]: %s", old_slug, new_slug, e)

        # 메타데이터 카탈로그 동기화 (이름 변경 시 메타데이터 초기화/손실 100% 영구 방지)
        if self.metadata_manager:
            try:
                self.metadata_manager.rename_metadata(clean_old, new_rel_path)
            except Exception as e:
                logger.warning("메타데이터 이름변경 동기화 실패 [%s -> %s]: %s", clean_old, new_rel_path, e)
        else:
            try:
                from .metadata_service import DocumentMetadataManager
                meta_mgr = DocumentMetadataManager(self.settings)
                meta_mgr.rename_metadata(clean_old, new_rel_path)
            except Exception as e:
                logger.debug("폴백 메타데이터 이름변경 동기화 실패: %s", e)

        # 활성 색인(page_store.json, flat_chunk docs.json, vectors.npz) 식별자 및 내용 원자적 이전
        try:
            prepare_ragcore_imports(self.settings)
            from ..ragcore.rag3.models import get_backend
            from ..ragcore.rag3.add_doc import rename_document_index, invalidate_flat_cache

            rag_config = self._get_rag_config()
            rag_backend = get_backend(rag_config)

            idx_res = rename_document_index(
                rag_config,
                rag_backend,
                old_slug=old_slug,
                new_slug=new_slug,
                old_rel_path=clean_old,
                new_rel_path=new_rel_path,
                old_name=old_target.name,
                new_name=safe_new_name,
            )
            invalidate_flat_cache()

            if idx_res.get("index_updated") and self.rag_adapter and hasattr(self.rag_adapter, "reload"):
                try:
                    self.rag_adapter.reload()
                except Exception as rel_err:
                    logger.debug("RAG 어댑터 리로드 알림: %s", rel_err)

            logger.info("[%s -> %s] 색인 내용 원자적 이전 완료 (페이지: %d, 청크: %d)",
                        old_slug, new_slug, idx_res.get("pages_migrated", 0), idx_res.get("chunks_migrated", 0))
        except Exception as e:
            logger.warning("[%s -> %s] 색인 내용 이전 건너뜀/실패 (색인 전 파일이거나 경고): %s", old_slug, new_slug, e)

        stat = new_target.stat()
        return {
            "old_rel_path": clean_old,
            "new_rel_path": new_rel_path,
            "name": safe_new_name,
            "size_formatted": _format_size(stat.st_size),
        }


class _LogCapturingHandler(logging.Handler):
    """실시간 로그를 캡처하여 ReindexRunner 버퍼에 전송하는 핸들러."""

    def __init__(self, callback: Callable[[str, Optional[str], Optional[int]], None]):
        super().__init__()
        self.callback = callback
        self.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))

    def emit(self, record: logging.LogRecord):
        # HTTP 액세스 로그나 uvicorn 통신/핑 로그, httpx 내부 통신 로그는 필터링
        if record.name.startswith("uvicorn") or record.name.startswith("httpx") or "HTTP/1.1" in record.getMessage() or ": ping" in record.getMessage():
            return
        try:
            msg = self.format(record)
            stage = None
            progress = None
            if any(k in msg for k in ("카탈로그", "1단계", "스캔", "documents")):
                stage = "scan"
                progress = 15
            elif any(k in msg for k in ("2단계", "파싱", "캐시", "추출", "슬라이드", "매칭 리포트")):
                stage = "parse"
                progress = 35
            elif any(k in msg for k in ("3단계", "청크", "위생", "청크 분할")):
                stage = "chunk"
                progress = 55
            elif any(k in msg for k in ("4단계", "임베딩", "FlatChunkIndex", "페이지 벡터 색인", "Chroma DB", "적재 중")):
                stage = "embed"
                progress = 75
            elif any(k in msg for k in ("5단계", "승격", "교체 완료", "핫리로드")):
                stage = "promote"
                progress = 92
            self.callback(msg, stage, progress)
        except Exception:
            pass


class ReindexRunner:
    """백그라운드 재색인 실행 관리자."""

    def __init__(self, settings: Settings, rag_adapter=None):
        self.settings = settings
        self.rag_adapter = rag_adapter
        self.docs_dir = Path(settings.raw_data_dir) / "documents" if hasattr(settings, "raw_data_dir") else (
            Path(settings.project_root) / "chatbot_demo_v2" / "raw_data" / "documents"
        )
        if not self.docs_dir.is_dir():
            self.docs_dir = Path(__file__).resolve().parents[1] / "raw_data" / "documents"
        self.docs_dir.mkdir(parents=True, exist_ok=True)

        self._lock = threading.Lock()
        self.status = "idle"  # idle | running | completed | failed
        self.stage = "ready"  # ready | scan | parse | chunk | embed | promote
        self.progress_pct = 0
        self.started_at: Optional[str] = None
        self.finished_at: Optional[str] = None
        self.elapsed_s: float = 0.0
        self.error_msg: Optional[str] = None
        self.summary: Optional[dict[str, Any]] = None
        self.logs: list[str] = []
        self._listeners: list[asyncio.Queue] = []
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        pkg_root = Path(__file__).resolve().parents[1]
        self.live_reports_dir = pkg_root / "runtime" / "reports"
        self.live_log_file = self.live_reports_dir / "reindex_live.log"
        self.live_status_file = self.live_reports_dir / "reindex_status.json"

    def get_state(self) -> dict[str, Any]:
        """현재 재색인 상태 스냅샷 (메모리 스레드 상태 + CLI live_log 동시 동기화)."""
        with self._lock:
            # 1. 만약 웹 스레드가 직접 돌고 있거나 이미 메모리에 완료/실패 상태가 있다면 메모리 상태 우선
            if self.status in ("running", "completed", "failed") and self.started_at:
                return {
                    "status": self.status,
                    "stage": self.stage,
                    "progress_pct": self.progress_pct,
                    "started_at": self.started_at,
                    "finished_at": self.finished_at,
                    "elapsed_seconds": round(self.elapsed_s, 1),
                    "error": self.error_msg,
                    "summary": self.summary,
                    "log_count": len(self.logs),
                    "recent_logs": self.logs[-50:] if self.logs else [],
                }

        # 2. 웹 스레드가 아직 한 번도 돌지 않은 idle 상태일 때만 CLI에서 최근 실행된 실시간 파일 상태 확인
        if self.live_status_file.is_file():
            try:
                st = json.loads(self.live_status_file.read_text(encoding="utf-8"))
                file_age = time.time() - self.live_status_file.stat().st_mtime
                status_str = st.get("status", "idle")

                # idle 상태이거나 10분 이상 지난 과거 파일이면 무시하여 과거 좀비 로그 주입 원천 차단
                if status_str != "idle" and file_age < 600:
                    logs = []
                    if self.live_log_file.is_file():
                        lines = [ln.strip() for ln in self.live_log_file.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
                        logs = lines[-50:]

                    # 파일이 2분 넘게 갱신되지 않았는데 여전히 running이면 완료로 처리
                    if status_str == "running" and file_age > 120:
                        status_str = "completed"

                    # CLI 로그가 있고 최근에 갱신되었다면 반환
                    if logs or status_str in ("running", "completed"):
                        return {
                            "status": status_str,
                            "stage": st.get("stage", "ready"),
                            "progress_pct": st.get("progress_pct", 100 if status_str == "completed" else 0),
                            "started_at": st.get("started_at"),
                            "finished_at": st.get("updated_at") if status_str in ("completed", "failed") else None,
                            "elapsed_seconds": round(st.get("elapsed_seconds", 0.0), 1),
                            "error": st.get("error"),
                            "summary": st.get("summary"),
                            "log_count": len(logs),
                            "recent_logs": logs,
                        }
            except Exception as e:
                logger.debug("live_status 읽기 실패: %s", e)

        with self._lock:
            return {
                "status": self.status,
                "stage": self.stage,
                "progress_pct": self.progress_pct,
                "started_at": self.started_at,
                "finished_at": self.finished_at,
                "elapsed_seconds": round(self.elapsed_s, 1),
                "error": self.error_msg,
                "summary": self.summary,
                "log_count": len(self.logs),
                "recent_logs": self.logs[-50:] if self.logs else [],
            }

    def _add_log(self, text: str, stage: Optional[str] = None, progress: Optional[int] = None):
        stamp = now_kst_time_str()
        line = f"[{stamp}] {text}"
        with self._lock:
            self.logs.append(line)
            if len(self.logs) > 1000:
                self.logs.pop(0)
            if stage is not None:
                self.stage = stage
            if progress is not None:
                self.progress_pct = max(self.progress_pct, min(progress, 100))

        # 라이브 파일에도 실시간 동기화 기록
        try:
            self.live_reports_dir.mkdir(parents=True, exist_ok=True)
            with open(self.live_log_file, "a", encoding="utf-8") as f:
                f.write(line + "\n")
                f.flush()
        except Exception:
            pass

        # SSE 리스너 알림 (스레드 안전)
        payload = {
            "type": "log",
            "log": line,
            "status": self.status,
            "stage": self.stage,
            "progress_pct": self.progress_pct,
        }
        for q in list(self._listeners):
            try:
                if self._loop and self._loop.is_running():
                    self._loop.call_soon_threadsafe(q.put_nowait, payload)
                else:
                    q.put_nowait(payload)
            except Exception:
                pass

    def _drain_listeners(self) -> None:
        """대기 중인 모든 SSE 큐의 잔여 메시지를 비워 이전 로그가 흘러가지 않도록 방지."""
        for q in list(self._listeners):
            while not q.empty():
                try:
                    q.get_nowait()
                except Exception:
                    break

    def start_reindex(self, force: bool = False) -> bool:
        """비동기 스레드로 재색인 파이프라인 시작."""
        with self._lock:
            if self.status == "running":
                return False
            self.status = "running"
            self.stage = "scan"
            self.progress_pct = 5
            self.started_at = now_kst_str()
            self.finished_at = None
            self.elapsed_s = 0.0
            self.error_msg = None
            self.summary = None
            self.logs.clear()
            self._drain_listeners()

        # 디스크의 이전 실행 라이브 로그 및 상태 파일도 물리적으로 완전 삭제 후 새 파일로 생성 (과거 좀비 로그 섞임 100% 원천 차단)
        try:
            self.live_reports_dir.mkdir(parents=True, exist_ok=True)
            if self.live_log_file.is_file():
                self.live_log_file.unlink(missing_ok=True)
            if self.live_status_file.is_file():
                self.live_status_file.unlink(missing_ok=True)

            self.live_log_file.write_text("", encoding="utf-8")
            self.live_status_file.write_text(json.dumps({
                "status": "running",
                "stage": "scan",
                "progress_pct": 5,
                "started_at": self.started_at,
                "updated_at": self.started_at
            }, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            logger.debug("시작 시 live 파일 초기화 실패: %s", e)

        mode_text = "전체 완전 재파싱 & 강제 재색인" if force else "고속 증분 재색인 (파싱 캐시 재사용)"
        self._add_log(f"🚀 RAG 전처리 및 재색인 파이프라인을 시작합니다. (모드: {mode_text})", stage="scan", progress=5)

        thread = threading.Thread(
            target=self._run_pipeline,
            args=(force,),
            name="reindex-pipeline-worker",
            daemon=True,
        )
        thread.start()
        return True

    def start_unindexed_reindex(self, doc_manager: DocumentManager) -> bool:
        """비동기 스레드로 미색인 문서 전용 고속 자가치유 파이프라인 시작 및 실시간 SSE 스트리밍."""
        with self._lock:
            if self.status == "running":
                return False
            self.status = "running"
            self.stage = "scan"
            self.progress_pct = 5
            self.started_at = now_kst_str()
            self.finished_at = None
            self.elapsed_s = 0.0
            self.error_msg = None
            self.summary = None
            self.logs.clear()
            self._drain_listeners()

        try:
            self.live_reports_dir.mkdir(parents=True, exist_ok=True)
            if self.live_log_file.is_file():
                self.live_log_file.unlink(missing_ok=True)
            if self.live_status_file.is_file():
                self.live_status_file.unlink(missing_ok=True)
            self.live_log_file.write_text("", encoding="utf-8")
            self.live_status_file.write_text(json.dumps({
                "status": "running",
                "stage": "scan",
                "progress_pct": 5,
                "started_at": self.started_at,
                "updated_at": self.started_at
            }, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception as e:
            logger.debug("unindexed 시작 시 live 파일 초기화 실패: %s", e)

        self._add_log("🚀 미색인 대상 고속 재색인 파이프라인 가동 요청 접수", stage="scan", progress=5)

        def _worker():
            t0 = time.time()
            try:
                res = doc_manager.self_heal_unindexed_documents(runner=self)
                elapsed = round(time.time() - t0, 1)
                with self._lock:
                    self.status = "completed"
                    self.stage = "ready"
                    self.progress_pct = 100
                    self.finished_at = now_kst_str()
                    self.elapsed_s = elapsed
                    self.summary = res

                # 디스크 상태 파일도 완료 상태로 동기화
                try:
                    self.live_status_file.write_text(json.dumps({
                        "status": "completed",
                        "stage": "ready",
                        "progress_pct": 100,
                        "started_at": self.started_at,
                        "updated_at": self.finished_at,
                        "finished_at": self.finished_at,
                        "elapsed_seconds": elapsed,
                        "summary": res,
                    }, ensure_ascii=False, indent=2), encoding="utf-8")
                except Exception:
                    pass

                done_payload = {
                    "type": "completed",
                    "status": "completed",
                    "stage": "ready",
                    "progress_pct": 100,
                    "summary": res,
                    "elapsed_seconds": elapsed,
                }
                for q in list(self._listeners):
                    try:
                        if self._loop and self._loop.is_running():
                            self._loop.call_soon_threadsafe(q.put_nowait, done_payload)
                        else:
                            q.put_nowait(done_payload)
                    except Exception:
                        pass
            except Exception as exc:
                elapsed = round(time.time() - t0, 1)
                err_text = str(exc)
                logger.exception("미색인 재색인 실패: %s", exc)
                self._add_log(f"❌ 미색인 재색인 실패: {err_text}", stage="ready")
                with self._lock:
                    self.status = "failed"
                    self.stage = "ready"
                    self.progress_pct = 0
                    self.finished_at = now_kst_str()
                    self.elapsed_s = elapsed
                    self.error_msg = err_text

                fail_payload = {
                    "type": "failed",
                    "status": "failed",
                    "stage": "ready",
                    "error": err_text,
                    "elapsed_seconds": elapsed,
                }
                for q in list(self._listeners):
                    try:
                        if self._loop and self._loop.is_running():
                            self._loop.call_soon_threadsafe(q.put_nowait, fail_payload)
                        else:
                            q.put_nowait(fail_payload)
                    except Exception:
                        pass

        thread = threading.Thread(target=_worker, name="unindexed-reindex-worker", daemon=True)
        thread.start()
        return True

    def clear_logs(self) -> None:
        """터미널 로그 및 재색인 전용 임시 로그/상태 파일을 물리적으로 완전 삭제한다 (메인 서버 로그는 절대 보존)."""
        with self._lock:
            self.logs.clear()
            self._drain_listeners()
        try:
            if self.live_log_file.is_file():
                self.live_log_file.unlink(missing_ok=True)
            if self.live_status_file.is_file():
                self.live_status_file.unlink(missing_ok=True)
        except Exception as e:
            logger.debug("재색인 전용 임시 로그 파일 삭제 실패: %s", e)

    def reset_state(self) -> dict:
        """비정상 락 또는 오류 발생 시 파이프라인 상태를 강제로 정상 ready/idle 상태로 리셋하고 잔류 재색인 파일을 완전 삭제."""
        with self._lock:
            self.status = "idle"
            self.stage = "ready"
            self.progress_pct = 0
            self.started_at = None
            self.finished_at = None
            self.elapsed_s = 0.0
            self.error_msg = None
            self.summary = None
            self.logs.clear()
            self._drain_listeners()
        try:
            if self.live_log_file.is_file():
                self.live_log_file.unlink(missing_ok=True)
            if self.live_status_file.is_file():
                self.live_status_file.unlink(missing_ok=True)
        except Exception as e:
            logger.debug("재색인 상태 리셋 파일 삭제 실패: %s", e)
        return self.get_state()

    def _run_pipeline(self, force: bool):
        t0 = time.time()

        # 로그 인터셉터 설정 (루트 및 서브 로거 전체 바인딩)
        log_handler = _LogCapturingHandler(lambda msg, stg=None, prg=None: self._add_log(msg, stage=stg, progress=prg))
        target_loggers = [
            logging.getLogger(),
            logging.getLogger("chatbot_demo_v2"),
            logging.getLogger("ragcore"),
            logging.getLogger("scripts.reindex"),
        ]
        for l in target_loggers:
            l.addHandler(log_handler)

        try:
            prepare_ragcore_imports(self.settings)
            from ..scripts import reindex
            try:
                from rag3.index import clear_all_index_caches
                clear_all_index_caches()
            except Exception:
                pass

            mode_text = "전체 완전 재파싱 & 강제 재색인" if force else "고속 증분 재색인 (파싱 캐시 재사용)"
            self._add_log(f"📁 1단계: 원본 문서 및 카탈로그 스캔 시작... (모드: {mode_text})", stage="scan", progress=10)
            self._add_log(f"  - 관리 문서 디렉토리: {self.docs_dir}")

            summary = reindex.build(self.settings, force=force, docs_dir=self.docs_dir)
            self._add_log(f"✅ 새 색인 빌드 완료 (index_new): 총 {summary.get('documents_parsed', 0)}개 문서, {summary.get('total_pages', 0)}개 페이지, {summary.get('total_chunks', 0)}개 청크", stage="promote", progress=88)

            # 승격 (promote)
            self._add_log("🔄 5단계: 원자적 색인 승격 (index_new → index)...", stage="promote", progress=90)
            reindex.promote(self.settings)
            self._add_log("🎉 색인 원자적 교체 완료! (기존 색인은 index_old로 백업됨)", progress=95)

            # RAG 어댑터 핫리로드
            if self.rag_adapter and hasattr(self.rag_adapter, "reload"):
                self._add_log("⚡ 활성 RAG 엔진 메모리 핫리로드 중...", progress=98)
                try:
                    self.rag_adapter.reload()
                    self._add_log("✅ RAG 엔진 핫리로드 성공! 새 색인이 즉시 반영되었습니다.")
                except Exception as e:
                    self._add_log(f"⚠️ RAG 엔진 핫리로드 경고 (질문 시 자동 초기화됨): {e}")

            elapsed = round(time.time() - t0, 1)
            with self._lock:
                self.status = "completed"
                self.stage = "ready"
                self.progress_pct = 100
                self.finished_at = now_kst_str()
                self.elapsed_s = elapsed
                self.summary = summary

            self._add_log(f"✨ 모든 전처리 및 재색인 작업이 성공적으로 완료되었습니다! (총 소요 시간: {elapsed}초)", progress=100)

            # 디스크 라이브 상태 파일도 100% 완료 상태로 즉시 동기화
            try:
                self.live_status_file.write_text(json.dumps({
                    "status": "completed",
                    "stage": "ready",
                    "progress_pct": 100,
                    "started_at": self.started_at,
                    "updated_at": self.finished_at,
                    "finished_at": self.finished_at,
                    "elapsed_seconds": elapsed,
                    "summary": summary,
                }, ensure_ascii=False, indent=2), encoding="utf-8")
            except Exception:
                pass

            # 완료 이벤트 발송
            done_payload = {
                "type": "completed",
                "status": "completed",
                "stage": "ready",
                "progress_pct": 100,
                "summary": summary,
                "elapsed_seconds": elapsed,
            }
            for q in list(self._listeners):
                try:
                    if self._loop and self._loop.is_running():
                        self._loop.call_soon_threadsafe(q.put_nowait, done_payload)
                    else:
                        q.put_nowait(done_payload)
                except Exception:
                    pass

        except BaseException as exc:
            elapsed = round(time.time() - t0, 1)
            err_text = str(exc)
            logger.exception("재색인 파이프라인 실패: %s", exc)
            self._add_log(f"❌ 재색인 파이프라인 실패: {err_text}", stage="ready")
            with self._lock:
                self.status = "failed"
                self.stage = "ready"
                self.finished_at = now_kst_str()
                self.elapsed_s = elapsed
                self.error_msg = err_text

            # 디스크 라이브 상태 파일도 실패 상태로 즉시 동기화
            try:
                self.live_status_file.write_text(json.dumps({
                    "status": "failed",
                    "stage": "ready",
                    "progress_pct": 0,
                    "started_at": self.started_at,
                    "updated_at": self.finished_at,
                    "finished_at": self.finished_at,
                    "elapsed_seconds": elapsed,
                    "error": err_text,
                }, ensure_ascii=False, indent=2), encoding="utf-8")
            except Exception:
                pass

            fail_payload = {
                "type": "failed",
                "status": "failed",
                "stage": "ready",
                "error": err_text,
                "elapsed_seconds": elapsed,
            }
            for q in list(self._listeners):
                try:
                    if self._loop and self._loop.is_running():
                        self._loop.call_soon_threadsafe(q.put_nowait, fail_payload)
                    else:
                        q.put_nowait(fail_payload)
                except Exception:
                    pass

        finally:
            for l in target_loggers:
                try:
                    l.removeHandler(log_handler)
                except Exception:
                    pass

    def register_listener(self) -> asyncio.Queue:
        """SSE 스트림용 큐 등록."""
        try:
            self._loop = asyncio.get_running_loop()
        except RuntimeError:
            pass
        q: asyncio.Queue = asyncio.Queue()
        self._listeners.append(q)
        return q

    def unregister_listener(self, q: asyncio.Queue):
        """SSE 스트림용 큐 해제."""
        if q in self._listeners:
            self._listeners.remove(q)
