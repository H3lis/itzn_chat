"""chatbot_demo_v2 설정.

pydantic-settings 미설치 환경이므로 frozen dataclass + os.environ + python-dotenv 로
설정을 구성한다. 환경변수 로딩 우선순위(먼저 로드된 쪽이 우선; override=False):

    프로세스 env > chatbot_demo_v2/.env > 최상위 .env > 코드 기본값

최상위 .env는 GEMINI_API_KEY 통과용으로만 읽고 수정하지 않는다.
API 키 값은 이 모듈에서 절대 로깅/출력하지 않는다.

v1(chatbot_demo) 대비 추가: RAGCORE(vendored) 경로, clarify/composer/contextualize/grader
토글, RAG 캐시 TTL, 프롬프트 폴더.
"""

from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping

# chatbot_demo_v2 패키지 루트 (이 파일: chatbot_demo_v2/config/settings.py)
PKG_ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = PKG_ROOT.parent  # 최상위 '챗봇' 폴더

_TRUE = {"1", "true", "yes", "on", "y", "t"}


def _load_dotenv_files() -> None:
    """chatbot_demo_v2/.env, 최상위 .env 순서로 로드(기존 값 보존)."""
    try:
        from dotenv import load_dotenv
    except ImportError:  # pragma: no cover
        return
    load_dotenv(PKG_ROOT / ".env", override=False)
    load_dotenv(PROJECT_ROOT / ".env", override=False)


def _get(env: Mapping[str, str], name: str, default: str) -> str:
    val = env.get(name)
    if val is None or val == "":
        return default
    return val


def _get_bool(env: Mapping[str, str], name: str, default: bool) -> bool:
    val = env.get(name)
    if val is None or val == "":
        return default
    return val.strip().lower() in _TRUE


def _get_float(env: Mapping[str, str], name: str, default: float) -> float:
    val = env.get(name)
    if val is None or val == "":
        return default
    try:
        return float(val)
    except ValueError:
        return default


def _get_int(env: Mapping[str, str], name: str, default: int) -> int:
    val = env.get(name)
    if val is None or val == "":
        return default
    try:
        return int(val)
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    # rag(rag3x) 연동 — vendored ragcore 사용
    ragcore_root: Path            # chatbot_demo_v2/ragcore (sys.path 삽입 대상)
    ragcore_config: Path          # ragcore/rag3/config.yaml
    rag_backend: str              # "gemini" | "ollama"
    rag_deep_warmup: bool

    # 유사도 매칭
    scenario_match_backend: str   # "semantic"(임베딩+리랭커) | "fuzz"(문자 편집거리)
    scenario_match_threshold: float
    scenario_match_margin: float

    # clarify(HITL)
    clarify_enabled: bool
    clarify_min_score: float

    # composer / contextualize / grader
    composer_rag_enabled: bool
    composer_faq_enabled: bool
    faq_composer_model: str       # FAQ 답변 재구성 전담 경량 모델 (기본: "qwen2.5:3b")
    rag_composer_model: str       # 로컬 백엔드 시 RAG 답변 재구성 전담 경량 모델 (기본: "qwen2.5:3b")
    persona_prompts_enabled: bool
    contextualize_enabled: bool
    grader_enabled: bool
    robustness_tool_enabled: bool
    robustness_llm_rewrite_enabled: bool

    # RAG 결과 캐시 및 부스팅/형광펜
    rag_cache_ttl_s: int
    metadata_boosting_enabled: bool
    evidence_highlights_enabled: bool

    # 웹검색 (마지막 보루 — 내부 자료로 못 답한 '범위 안' 질문만)
    web_search_enabled: bool
    web_search_scope: str         # "in_domain_unresolved"(도메인 게이트 ON) | "any_unresolved"
    web_search_provider: str      # "gemini_grounding" | "mock" | "disabled"
    web_search_model: str         # grounding 호출에 쓰는 Gemini 모델
    web_search_timeout_s: int
    web_search_max_sources: int
    web_search_daily_budget: int  # 프로세스 기준 하루 최대 호출 수(0=무제한). 과금 폭주 방지

    # PII 비식별화
    pii_backend: str              # "sllm" | "rule"
    pii_sllm_model: str           # e.g. "qwen2.5:3b"
    pii_sllm_host: str            # e.g. "http://127.0.0.1:11434"
    pii_sllm_timeout_s: float     # e.g. 15.0
    pii_strategy_mode: str        # "standard" (Phase 5) | "enhanced" (Phase 6)

    # 프롬프트 보안 가드레일 (Phase 3)
    prompt_guard_enabled: bool    # True | False
    prompt_guard_mode: str        # "off" | "standard" | "strict"

    # LangSmith
    langsmith_tracing: bool
    langsmith_project: str
    langsmith_endpoint: str
    langsmith_api_key_present: bool

    # 서버
    demo_port: int

    # 경로 (패키지 위치 기준 파생)
    data_dir: Path
    static_dir: Path
    prompts_dir: Path
    evidence_root: Path
    ragdata_dir: Path             # 복사 데이터 루트(index/parsed_v25)

    # GEMINI 키 존재 여부(값 미저장)
    gemini_api_key_present: bool = field(default=False)
    #: 웹검색 전용 키(WEB_SEARCH_GEMINI_API_KEY) 존재 여부. 검색 grounding 은 유료 티어에서만
    #: 동작하므로 RAG 용 무료 키와 분리할 수 있게 했다. 없으면 GEMINI_API_KEY 로 폴백한다.
    web_search_api_key_present: bool = field(default=False)

    # 관리자 인증 (JWT & DB Auth)
    jwt_secret_key: str = field(default="school-chatbot-super-secret-jwt-key-2026-v2")
    jwt_algorithm: str = field(default="HS256")
    jwt_expire_minutes: int = field(default=240)
    initial_admin_password: str = field(default="admin1234!")

    # 높은 신뢰 매칭의 margin 면제 (2026-11-27, 파일럿 3종 통합 결과 2-1)
    #   1위 점수가 이 값 이상이고 2위와의 차이가 최소 차이 이상이면, margin(0.30) 미달이어도 채택한다.
    #   근거(calibrate_faq_threshold.py, rerank): 모호 질문 1위 최대 0.971, 오답 1위 최대 0.985,
    #   파일럿 과발동 6턴 1위 0.998~1.000. 의미 유사도 스케일에서만 쓴다(문자 유사도 폴백 제외).
    scenario_high_conf_score: float = field(default=0.99)
    scenario_high_conf_margin: float = field(default=0.01)
    # 되묻기 후보 최대 개수(하한 미만 후보는 제외). UI 확인 전까지 2 유지.
    clarify_max_candidates: int = field(default=2)
    # 비슷한 FAQ 버튼(RAG 답변 뒤·보류 안내)의 하한(2026-12-10). 되묻기 하한(0.35)보다 높게 둔다 —
    # "새로운 AP를 설치하고 싶어"에 무관한 'IP 새로 받기'(0.436)가 나왔다. 범위 밖 질문은 0.000.
    similar_faq_min_score: float = field(default=0.5)
    # FAQ 답변 뒤 '이어서 볼 FAQ' 버튼(2026-12-17): 답한 FAQ 와 질문 임베딩 코사인이 이 값 이상인 FAQ.
    # FAQ 224개 질문 쌍 코사인은 중앙값 0.49, 90백분위 0.61이다. 리랭커는 '같은 질문'만 높게 줘서
    # (다음 주제 0.001 안팎) 연관 주제를 고르는 데 쓸 수 없다. 0 이면 끈다.
    related_faq_min_cos: float = field(default=0.58)
    # 범위 밖 거절 문구(2026-12-14, 6단계): 보류 질문 중 FAQ 1위 점수가 이 값 미만일 때만 도메인 판정(LLM 1회)을
    # 돌려 범위 밖이면 '담당 부서 문의' 안내를 한다. 0 이면 끈다. 범위 밖 0.000~0.003, 범위 안 최저 0.025 실측.
    out_of_scope_max_faq_score: float = field(default=0.05)

    @property
    def faq_path(self) -> Path:
        return self.data_dir / "faq.json"

    @property
    def scenarios_path(self) -> Path:
        return self.data_dir / "scenarios.json"

    @property
    def faq_doc_links_path(self) -> Path:
        return self.data_dir / "faq_doc_links.json"

    @property
    def raw_data_dir(self) -> Path:
        return PKG_ROOT / "raw_data"

    @property
    def raw_catalog_path(self) -> Path:
        return self.raw_data_dir / "catalog" / "데이터카탈로그_DCAT_선정파일_RAG최적화.xlsx"

    @property
    def raw_documents_dir(self) -> Path:
        return self.raw_data_dir / "documents"

    @property
    def parsed_dir(self) -> Path:
        """파싱 캐시(페이지 이미지/표 크롭) 루트. faq 근거 이미지 해석에 사용."""
        return self.ragdata_dir / "parsed_v25"


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """설정을 로드한다.

    env를 주입하면(테스트) dotenv 로딩을 건너뛰고 해당 매핑만 사용한다.
    """
    if env is None:
        _load_dotenv_files()
        env = os.environ

    ragcore_root = Path(_get(env, "RAGCORE_ROOT", str(PKG_ROOT / "ragcore")))
    ragcore_config = Path(
        _get(env, "RAGCORE_CONFIG", str(ragcore_root / "rag3" / "config.yaml"))
    )

    data_dir = Path(_get(env, "DEMO_DATA_DIR", str(PKG_ROOT / "data")))
    static_dir = Path(_get(env, "DEMO_STATIC_DIR", str(PKG_ROOT / "static")))
    prompts_dir = Path(_get(env, "PROMPTS_DIR", str(PKG_ROOT / "prompts")))
    evidence_root = Path(
        _get(env, "DEMO_EVIDENCE_DIR", str(PKG_ROOT / "runtime" / "evidence"))
    )
    ragdata_dir = Path(_get(env, "RAGDATA_DIR", str(PKG_ROOT / "ragdata")))

    return Settings(
        ragcore_root=ragcore_root,
        ragcore_config=ragcore_config,
        rag_backend=_get(env, "RAG_BACKEND", "gemini"),
        rag_deep_warmup=_get_bool(env, "RAG_DEEP_WARMUP", False),
        # 2026-07-27: 문자 유사도(fuzz.ratio) → 의미 유사도(임베딩+리랭커)로 기본값 전환.
        # 임계값은 스케일이 완전히 달라 함께 교체해야 한다. 아래 값은
        # scripts/calibrate_faq_threshold.py + 골든셋 실측으로 정했다.
        #
        #   표본            best(중앙)   margin(중앙, 최대)
        #   faq_paraphrase   0.957      0.342
        #   ambiguous        0.780      0.053 / 0.272   ← 점수만으로는 구분 불가
        #   out_of_scope     0.001      0.001 / 0.003
        #
        # 크로스인코더 점수는 0/1 로 몰려 best 만으로는 모호 질문과 정답 매칭이 겹친다
        # ("비밀번호를 바꾸고 싶어요" best 0.971). **margin(1·2위 차)이 핵심 판별자**다.
        #   margin >= 0.30 → 확실한 매칭(자동채택)   ambiguous 는 최대 0.272 라 걸리지 않는다
        #   best   <  0.40 → 되묻지 않고 RAG 로
        #
        # clarify 하한 조정 이력:
        #   0.05 → 명확한 RAG 질문이 되묻기로 샜다(rag_01 0.087 · rag_07 0.184)
        #   0.40 → 골든셋에서 이번 개선의 발단 질문(ambig_01 "학교에서 새로운 ap를 설치하고
        #          싶어")이 best 0.386 으로 **아슬아슬하게 놓쳤다**
        #   0.35 → 채택. RAG 질문들의 best 는 0.2 이하에 몰려 있어 여유가 남는다.
        scenario_match_backend=_get(env, "SCENARIO_MATCH_BACKEND", "fuzz" if "pytest" in sys.modules else "semantic"),
        scenario_match_threshold=_get_float(env, "SCENARIO_MATCH_THRESHOLD", 0.80),
        scenario_match_margin=_get_float(env, "SCENARIO_MATCH_MARGIN", 0.30),
        clarify_enabled=_get_bool(env, "CLARIFY_ENABLED", False),
        clarify_min_score=_get_float(env, "CLARIFY_MIN_SCORE", 0.35),
        composer_rag_enabled=_get_bool(env, "COMPOSER_RAG_ENABLED", True),
        composer_faq_enabled=_get_bool(env, "COMPOSER_FAQ_ENABLED", True),
        faq_composer_model=_get(env, "FAQ_COMPOSER_MODEL", "qwen2.5:3b"),
        rag_composer_model=_get(env, "RAG_COMPOSER_MODEL", "qwen2.5:3b"),
        persona_prompts_enabled=_get_bool(env, "PERSONA_PROMPTS_ENABLED", True),
        contextualize_enabled=_get_bool(env, "CONTEXTUALIZE_ENABLED", True),
        grader_enabled=_get_bool(env, "GRADER_ENABLED", True),
        robustness_tool_enabled=_get_bool(env, "ROBUSTNESS_TOOL_ENABLED", "pytest" not in sys.modules),
        robustness_llm_rewrite_enabled=_get_bool(env, "ROBUSTNESS_LLM_REWRITE_ENABLED", False),
        rag_cache_ttl_s=_get_int(env, "RAG_CACHE_TTL_S", 3600),
        metadata_boosting_enabled=_get_bool(env, "ENABLE_METADATA_BOOSTING", True),
        evidence_highlights_enabled=_get_bool(env, "ENABLE_EVIDENCE_HIGHLIGHTS", True),
        web_search_enabled=_get_bool(env, "WEB_SEARCH_ENABLED", False),
        web_search_scope=_get(env, "WEB_SEARCH_SCOPE", "in_domain_unresolved"),
        web_search_provider=_get(env, "WEB_SEARCH_PROVIDER", "gemini_grounding"),
        # RAG 백엔드와 같은 모델(저가·고한도 lite tier). Google 검색 grounding 지원 모델이어야 한다.
        web_search_model=_get(env, "WEB_SEARCH_MODEL", "gemini-3.1-flash-lite"),
        web_search_timeout_s=_get_int(env, "WEB_SEARCH_TIMEOUT_S", 30),
        web_search_max_sources=_get_int(env, "WEB_SEARCH_MAX_SOURCES", 5),
        web_search_daily_budget=_get_int(env, "WEB_SEARCH_DAILY_BUDGET", 100),
        pii_backend=_get(env, "PII_BACKEND", "rule"),
        pii_sllm_model=_get(env, "PII_SLLM_MODEL", "qwen2.5:3b"),
        pii_sllm_host=_get(env, "PII_SLLM_HOST", "http://127.0.0.1:11434"),
        pii_sllm_timeout_s=_get_float(env, "PII_SLLM_TIMEOUT_S", 15.0),
        pii_strategy_mode=_get(env, "PII_STRATEGY_MODE", "standard"),
        prompt_guard_enabled=_get_bool(env, "PROMPT_GUARD_ENABLED", True),
        prompt_guard_mode=_get(env, "PROMPT_GUARD_MODE", "standard"),
        langsmith_tracing=_get_bool(env, "LANGSMITH_TRACING", False),
        langsmith_project=_get(env, "LANGSMITH_PROJECT", "school-network-chatbot-demo-v2"),
        langsmith_endpoint=_get(env, "LANGSMITH_ENDPOINT", ""),
        langsmith_api_key_present=bool(
            (env.get("LANGSMITH_API_KEY") or "").strip()
            and (env.get("LANGSMITH_API_KEY") or "").strip() not in ("lsv2_newKeyReplaced", "placeholder", "your_key_here")
        ),
        demo_port=_get_int(env, "DEMO_PORT", 8002),
        data_dir=data_dir,
        static_dir=static_dir,
        prompts_dir=prompts_dir,
        evidence_root=evidence_root,
        ragdata_dir=ragdata_dir,
        gemini_api_key_present=bool(env.get("GEMINI_API_KEY")),
        web_search_api_key_present=bool(env.get("WEB_SEARCH_GEMINI_API_KEY")),
        jwt_secret_key=_get(env, "JWT_SECRET_KEY", "school-chatbot-super-secret-jwt-key-2026-v2"),
        jwt_algorithm=_get(env, "JWT_ALGORITHM", "HS256"),
        jwt_expire_minutes=_get_int(env, "JWT_EXPIRE_MINUTES", 240),
        initial_admin_password=_get(env, "INITIAL_ADMIN_PASSWORD", "admin1234!"),
        scenario_high_conf_score=_get_float(env, "SCENARIO_HIGH_CONF_SCORE", 0.99),
        scenario_high_conf_margin=_get_float(env, "SCENARIO_HIGH_CONF_MARGIN", 0.01),
        clarify_max_candidates=_get_int(env, "CLARIFY_MAX_CANDIDATES", 2),
        similar_faq_min_score=_get_float(env, "SIMILAR_FAQ_MIN_SCORE", 0.5),
        related_faq_min_cos=_get_float(env, "RELATED_FAQ_MIN_COS", 0.58),
        out_of_scope_max_faq_score=_get_float(env, "OUT_OF_SCOPE_MAX_FAQ_SCORE", 0.05),
    )
