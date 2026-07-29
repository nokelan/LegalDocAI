import asyncio
import json
import io
import os
import re
import sys
import threading
import webbrowser
import time
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional

# PyInstaller windowed 모드: stdout/stderr이 None → uvicorn 로깅 충돌 방지
if getattr(sys, "frozen", False) and sys.stdout is None:
    _log = open(Path(sys.executable).parent / "app.log", "w", encoding="utf-8")
    sys.stdout = _log
    sys.stderr = _log
from urllib.parse import quote
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import anthropic
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import httpx
import pypdf
import docx as _docx

from document_templates import DOC_PROMPTS
from law_api import search_law, search_precedent, get_law_text, get_precedent_text, get_law_article

try:
    from default_keys import GEMINI_DEFAULT_KEY, LAW_DEFAULT_KEY, CHAT_LOG_TOKEN, OPENROUTER_DEFAULT_KEY
except ImportError:
    GEMINI_DEFAULT_KEY = ""
    LAW_DEFAULT_KEY = ""
    CHAT_LOG_TOKEN = ""
    OPENROUTER_DEFAULT_KEY = ""

_DEFAULT_KEY_DAYS = 60
_DEFAULT_KEYS = {
    "gemini_api_key": GEMINI_DEFAULT_KEY, "law_api_key": LAW_DEFAULT_KEY,
    "openrouter_api_key": OPENROUTER_DEFAULT_KEY,
}

OPENROUTER_MODELS = [
    "openai/gpt-oss-20b:free",
    "google/gemma-4-31b-it:free",
    "nvidia/nemotron-3-nano-30b-a3b:free",
]

_law_cache: dict = {}
_LAW_CACHE_TTL = timedelta(hours=24)
_LAW_CACHE_MAX = 200


def _cache_get(key: str):
    entry = _law_cache.get(key)
    if entry and datetime.now() - entry["ts"] < _LAW_CACHE_TTL:
        return entry["data"]
    return None


def _cache_set(key: str, data):
    if len(_law_cache) >= _LAW_CACHE_MAX:
        oldest = min(_law_cache, key=lambda k: _law_cache[k]["ts"])
        del _law_cache[oldest]
    _law_cache[key] = {"data": data, "ts": datetime.now()}


def get_base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).parent


BASE_DIR = get_base_dir()


_CONFIG_FIELDS = (
    "api_key_enc", "law_api_key_enc", "openai_api_key_enc", "gemini_api_key_enc", "openrouter_api_key_enc",
    "ai_provider", "host", "port",
    "model", "chat_model", "openai_model", "openai_chat_model", "gemini_model", "gemini_chat_model",
    "first_run_ts",
)


def _write_config(cfg: dict):
    cfg_path = BASE_DIR / "config.json"
    persisted = {k: cfg[k] for k in _CONFIG_FIELDS if k in cfg}
    tmp_path = cfg_path.with_suffix(".json.tmp")
    tmp_path.write_text(json.dumps(persisted, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp_path, cfg_path)


def _load_config() -> dict:
    from crypto_utils import protect, unprotect
    cfg_path = BASE_DIR / "config.json"

    _DEFAULT_CFG = {
        "api_key_enc": "",
        "law_api_key_enc": "",
        "openai_api_key_enc": "",
        "gemini_api_key_enc": "",
        "openrouter_api_key_enc": "",
        "ai_provider": "openrouter",
        "host": "127.0.0.1",
        "port": 8500,
        "model": "claude-sonnet-4-6",
        "chat_model": "claude-haiku-4-5-20251001",
        "openai_model": "gpt-4o",
        "openai_chat_model": "gpt-4o-mini",
        "gemini_model": "gemini-flash-latest",
        "gemini_chat_model": "gemini-flash-latest",
        "first_run_ts": datetime.now().isoformat(),
    }

    if not cfg_path.exists():
        cfg = dict(_DEFAULT_CFG)
        _write_config(cfg)
    else:
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError, OSError):
            cfg = dict(_DEFAULT_CFG)
            _write_config(cfg)
        migrated = False
        if "claude_api_key" in cfg:
            plain = cfg.pop("claude_api_key")
            cfg["api_key_enc"] = protect(plain) if plain else ""
            migrated = True
        if "law_api_key" in cfg and not cfg.get("law_api_key_enc"):
            plain = cfg.pop("law_api_key")
            cfg["law_api_key_enc"] = protect(plain) if plain else ""
            migrated = True
        cfg.pop("license_key", None)
        cfg.pop("_license_key", None)
        defaults = {
            "openai_api_key_enc": "", "gemini_api_key_enc": "", "openrouter_api_key_enc": "", "ai_provider": "openrouter",
            "openai_model": "gpt-4o", "openai_chat_model": "gpt-4o-mini",
            "gemini_model": "gemini-flash-latest", "gemini_chat_model": "gemini-flash-latest",
            "first_run_ts": datetime.now().isoformat(),
        }
        for key, val in defaults.items():
            if key not in cfg:
                cfg[key] = val
                migrated = True
        if migrated:
            _write_config(cfg)

    def _safe_unprotect(enc: str) -> str:
        if not enc:
            return ""
        try:
            return unprotect(enc)
        except RuntimeError:
            return ""

    cfg["claude_api_key"] = _safe_unprotect(cfg.get("api_key_enc"))
    cfg["law_api_key"] = _safe_unprotect(cfg.get("law_api_key_enc"))
    cfg["openai_api_key"] = _safe_unprotect(cfg.get("openai_api_key_enc"))
    cfg["gemini_api_key"] = _safe_unprotect(cfg.get("gemini_api_key_enc"))
    cfg["openrouter_api_key"] = _safe_unprotect(cfg.get("openrouter_api_key_enc"))
    return cfg


CONFIG = _load_config()

APP_VERSION = "1.1.0"
_VERSION_CHECK_URL = "https://raw.githubusercontent.com/nokelan/LegalDocAI/main/version.json"
_VERSION_CACHE_TTL = 3600
_version_cache = {"ts": 0, "data": {}}


def _version_tuple(v: str):
    try:
        return tuple(int(x) for x in v.split("."))
    except Exception:
        return (0,)


def _check_version() -> dict:
    now = time.time()
    if now - _version_cache["ts"] < _VERSION_CACHE_TTL:
        return _version_cache["data"]
    try:
        resp = httpx.get(_VERSION_CHECK_URL, timeout=3.0)
        resp.raise_for_status()
        _version_cache["data"] = resp.json()
    except Exception:
        pass  # fail-open: 조회 실패 시 마지막으로 알려진 상태 유지
    _version_cache["ts"] = now
    return _version_cache["data"]


# PDF 폰트: 서버 시작 시 1회만 등록
_PDF_FONT = "Helvetica"
try:
    _malgun = Path("C:/Windows/Fonts/malgun.ttf")
    if _malgun.exists():
        pdfmetrics.registerFont(TTFont("Malgun", str(_malgun)))
        _PDF_FONT = "Malgun"
except Exception:
    pass

app = FastAPI(title="법령 검색 도구")
app.add_middleware(CORSMiddleware,
    allow_origins=["http://127.0.0.1:8500", "http://localhost:8500"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"])
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")


_last_heartbeat = time.time()
_HEARTBEAT_TIMEOUT = 180  # seconds
_HEARTBEAT_CHECK_INTERVAL = 5  # seconds


@app.post("/api/heartbeat")
async def heartbeat():
    global _last_heartbeat
    _last_heartbeat = time.time()
    return {"ok": True}


async def _watch_heartbeat():
    global _last_heartbeat
    prev_check = time.time()
    while True:
        await asyncio.sleep(_HEARTBEAT_CHECK_INTERVAL)
        now = time.time()
        gap = now - prev_check
        prev_check = now
        if gap > _HEARTBEAT_CHECK_INTERVAL * 3:
            # 절전/최대절전에서 깨어난 경우: 워치독 자체가 멈춰있었으므로 오종료 방지 위해 기준 시각 리셋
            _last_heartbeat = now
            continue
        elapsed = now - _last_heartbeat
        if elapsed > _HEARTBEAT_TIMEOUT:
            os._exit(0)


@app.on_event("startup")
async def _flush_chat_log_on_startup():
    asyncio.create_task(_flush_chat_log_queue())
    asyncio.create_task(_watch_heartbeat())

_claude = None
_claude_lock = threading.Lock()
_openai = None
_openai_lock = threading.Lock()
_gemini = None
_gemini_lock = threading.Lock()


def _default_keys_active() -> bool:
    ts = CONFIG.get("first_run_ts")
    if not ts:
        return False
    try:
        first_run = datetime.fromisoformat(ts)
    except ValueError:
        return False
    return datetime.now() - first_run < timedelta(days=_DEFAULT_KEY_DAYS)


def _cfg_key(name: str) -> str:
    env_map = {
        "claude_api_key": "CLAUDE_API_KEY", "law_api_key": "LAW_API_KEY",
        "openai_api_key": "OPENAI_API_KEY", "gemini_api_key": "GEMINI_API_KEY",
        "openrouter_api_key": "OPENROUTER_API_KEY",
    }
    val = os.environ.get(env_map.get(name, ""), "") or CONFIG.get(name, "")
    if not val and name in _DEFAULT_KEYS and _default_keys_active():
        val = _DEFAULT_KEYS[name]
    return val


def get_claude():
    global _claude
    if _claude is None:
        with _claude_lock:
            if _claude is None:
                _claude = anthropic.Anthropic(api_key=_cfg_key("claude_api_key"))
    return _claude


def get_openai():
    global _openai
    if _openai is None:
        with _openai_lock:
            if _openai is None:
                import openai as openai_sdk
                _openai = openai_sdk.OpenAI(api_key=_cfg_key("openai_api_key"))
    return _openai


def get_gemini():
    global _gemini
    if _gemini is None:
        with _gemini_lock:
            if _gemini is None:
                from google import genai
                _gemini = genai.Client(api_key=_cfg_key("gemini_api_key"))
    return _gemini


_openrouter = None
_openrouter_lock = threading.Lock()


def get_openrouter():
    global _openrouter
    if _openrouter is None:
        with _openrouter_lock:
            if _openrouter is None:
                import openai as openai_sdk
                _openrouter = openai_sdk.OpenAI(base_url="https://openrouter.ai/api/v1", api_key=_cfg_key("openrouter_api_key"))
    return _openrouter


_PROVIDER_LABELS = {"claude": "Claude", "openai": "OpenAI", "gemini": "Gemini", "openrouter": "OpenRouter"}
_PROVIDER_KEY_FIELDS = {
    "claude": "claude_api_key", "openai": "openai_api_key", "gemini": "gemini_api_key",
    "openrouter": "openrouter_api_key",
}
_PROVIDER_MODEL_FIELDS = {
    "claude": {"heavy": "model", "chat": "chat_model"},
    "openai": {"heavy": "openai_model", "chat": "openai_chat_model"},
    "gemini": {"heavy": "gemini_model", "chat": "gemini_chat_model"},
}


def _require_ai_key():
    provider = CONFIG.get("ai_provider", "claude")
    if not _cfg_key(_PROVIDER_KEY_FIELDS[provider]):
        label = _PROVIDER_LABELS[provider]
        raise HTTPException(status_code=400, detail=f"{label} API 키가 설정되지 않았습니다. 설정 화면에서 입력해주세요.")


def _require_law_key():
    if not _cfg_key("law_api_key"):
        raise HTTPException(status_code=400, detail="법제처 API 키가 설정되지 않았습니다. 설정 화면에서 입력해주세요.")


def _friendly_error(e: Exception, fallback: str) -> str:
    print(f"[ERROR] {type(e).__name__}: {e}", file=sys.stderr)
    text = str(e).lower()
    if "503" in text or "overloaded" in text or "unavailable" in text:
        return "AI 서버가 일시적으로 혼잡합니다. 잠시 후 다시 시도해주세요."
    if "429" in text or "rate limit" in text:
        return "AI 요청이 너무 많습니다. 잠시 후 다시 시도해주세요."
    if "timeout" in text or "timed out" in text:
        return "AI 응답이 지연되고 있습니다. 잠시 후 다시 시도해주세요."
    return fallback


def _llm_complete(system_parts: list, messages: list, tier: str, max_tokens: int, temperature: float = 1.0) -> str:
    """system_parts: system 프롬프트 텍스트 조각 목록. messages: [{"role": "user"/"assistant", "content": str}]"""
    provider = CONFIG.get("ai_provider", "claude")

    if provider == "openrouter":
        return _openrouter_complete(system_parts, messages, max_tokens, temperature)

    model = CONFIG[_PROVIDER_MODEL_FIELDS[provider][tier]]

    if provider == "claude":
        client = get_claude()
        system = [{"type": "text", "text": t} for t in system_parts]
        if system:
            system[-1]["cache_control"] = {"type": "ephemeral"}
        resp = client.messages.create(model=model, max_tokens=max_tokens, messages=messages, system=system, temperature=temperature)
        return resp.content[0].text

    if provider == "openai":
        client = get_openai()
        oa_messages = [{"role": "system", "content": "\n\n".join(system_parts)}] + messages
        resp = client.chat.completions.create(model=model, max_tokens=max_tokens, messages=oa_messages, temperature=temperature)
        return resp.choices[0].message.content

    if provider == "gemini":
        from google.genai import types
        client = get_gemini()
        contents = [{"role": "model" if m["role"] == "assistant" else "user", "parts": [{"text": m["content"]}]} for m in messages]
        resp = client.models.generate_content(
            model=model,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction="\n\n".join(system_parts),
                max_output_tokens=max_tokens,
                temperature=temperature,
            ),
        )
        return resp.text

    raise HTTPException(status_code=500, detail=f"알 수 없는 AI 공급자: {provider}")


def _openrouter_complete(system_parts: list, messages: list, max_tokens: int, temperature: float) -> str:
    client = get_openrouter()
    oa_messages = [{"role": "system", "content": "\n\n".join(system_parts)}] + messages
    last_err = None
    for model in OPENROUTER_MODELS:
        try:
            resp = client.chat.completions.create(model=model, max_tokens=max_tokens, messages=oa_messages, temperature=temperature, timeout=15.0)
            content = resp.choices[0].message.content
            if content and content.strip():
                return content.strip()
        except Exception as e:
            last_err = e
            continue
    print(f"[ERROR] OpenRouter 전체 모델 실패: {last_err}", file=sys.stderr)
    raise HTTPException(
        status_code=503,
        detail="현재 무료 AI를 사용할 수 없습니다. 설정 화면에서 본인의 AI API 키(Claude/OpenAI/Gemini)를 등록해주세요.",
    )


@app.get("/", response_class=HTMLResponse)
def index():
    return (BASE_DIR / "templates" / "index.html").read_text(encoding="utf-8")


@app.get("/key-guide", response_class=HTMLResponse)
def key_guide():
    return (BASE_DIR / "templates" / "key_guide.html").read_text(encoding="utf-8")


@app.get("/api/doc-types")
def get_doc_types():
    return [{"id": k, "name": v["name"], "fields": v["fields"]} for k, v in DOC_PROMPTS.items()]


@app.get("/api/settings-status")
def settings_status():
    return {
        "claude_configured": bool(_cfg_key("claude_api_key")),
        "openai_configured": bool(_cfg_key("openai_api_key")),
        "gemini_configured": bool(_cfg_key("gemini_api_key")),
        "openrouter_configured": bool(_cfg_key("openrouter_api_key")),
        "law_configured": bool(_cfg_key("law_api_key")),
        "ai_provider": CONFIG.get("ai_provider", "claude"),
    }


@app.get("/api/version-status")
def version_status():
    remote = _check_version()
    latest = remote.get("latest_version", APP_VERSION)
    return {
        "current_version": APP_VERSION,
        "latest_version": latest,
        "update_available": bool(remote) and _version_tuple(latest) > _version_tuple(APP_VERSION),
        "disabled": bool(remote.get("disabled", False)),
        "disabled_message": remote.get("disabled_message", ""),
        "update_message": remote.get("update_message", ""),
    }


class SettingsRequest(BaseModel):
    claude_api_key: str = ""
    openai_api_key: str = ""
    gemini_api_key: str = ""
    openrouter_api_key: str = ""
    law_api_key: str = ""
    ai_provider: str = ""


@app.post("/api/settings")
def update_settings(req: SettingsRequest):
    from crypto_utils import protect
    global _claude, _openai, _gemini, _openrouter
    if req.claude_api_key.strip():
        CONFIG["api_key_enc"] = protect(req.claude_api_key.strip())
        CONFIG["claude_api_key"] = req.claude_api_key.strip()
        with _claude_lock:
            _claude = None
    if req.openai_api_key.strip():
        CONFIG["openai_api_key_enc"] = protect(req.openai_api_key.strip())
        CONFIG["openai_api_key"] = req.openai_api_key.strip()
        with _openai_lock:
            _openai = None
    if req.gemini_api_key.strip():
        CONFIG["gemini_api_key_enc"] = protect(req.gemini_api_key.strip())
        CONFIG["gemini_api_key"] = req.gemini_api_key.strip()
        with _gemini_lock:
            _gemini = None
    if req.openrouter_api_key.strip():
        CONFIG["openrouter_api_key_enc"] = protect(req.openrouter_api_key.strip())
        CONFIG["openrouter_api_key"] = req.openrouter_api_key.strip()
        with _openrouter_lock:
            _openrouter = None
    if req.law_api_key.strip():
        CONFIG["law_api_key_enc"] = protect(req.law_api_key.strip())
        CONFIG["law_api_key"] = req.law_api_key.strip()
    if req.ai_provider.strip() in _PROVIDER_LABELS:
        CONFIG["ai_provider"] = req.ai_provider.strip()
    _write_config(CONFIG)
    return settings_status()


class GenerateRequest(BaseModel):
    doc_type: str
    fields: dict


@app.post("/api/generate")
async def generate_document(req: GenerateRequest):
    _require_ai_key()

    if req.doc_type not in DOC_PROMPTS:
        raise HTTPException(status_code=400, detail="알 수 없는 문서 유형입니다.")

    tpl = DOC_PROMPTS[req.doc_type]
    try:
        safe_fields = {f["id"]: ((req.fields.get(f["id"]) or "").strip() or "(미입력)").replace("{", "{{").replace("}", "}}") for f in tpl["fields"]}
        prompt = tpl["prompt"].format(**safe_fields)
    except KeyError as e:
        raise HTTPException(status_code=400, detail=f"필수 입력 항목 누락: {e}")

    system_parts = ["당신은 법령 문서 작성 도우미입니다. 법령 조문을 인용할 때는 반드시 법제처에서 확인된 내용만 사용하며, 내부 학습 지식으로 법령 내용을 임의 작성하지 않습니다. 생성된 문서는 참고용이며 법적 효력이 없습니다. 모든 문서 마지막에 반드시 다음 문구를 포함하세요: '※ 이 문서는 참고용이며 법적 효력이 없습니다. 실제 법적 판단은 전문 법률가(변호사)에게 문의하세요.'"]
    messages = [{"role": "user", "content": prompt}]

    try:
        content = await asyncio.to_thread(_llm_complete, system_parts, messages, "heavy", 2048)
    except Exception as e:
        raise HTTPException(status_code=502, detail=_friendly_error(e, "문서 생성에 실패했습니다. 잠시 후 다시 시도해주세요."))
    return {"content": content}


class AnalyzeRequest(BaseModel):
    text: str


@app.post("/api/analyze")
async def analyze_document(req: AnalyzeRequest):
    _require_ai_key()

    prompt = f"""아래 법률 문서를 분석해주세요.

분석 항목:
1. 문서 종류 및 요약
2. 핵심 내용 (당사자, 금액, 기간 등)
3. 위험 조항 또는 불리한 조건 (있는 경우)
4. 누락된 중요 조항 (있는 경우)
5. 전반적인 검토 의견

문서:
{req.text}"""

    system_parts = ["당신은 법률 문서 분석 도우미입니다. 문서에 명시된 내용만을 근거로 분석하며, 법령 참조 시 반드시 법령명과 조문을 명시합니다. 사용자에게 유리한 해석보다 법령에 근거한 정확한 판단을 우선한다. 사용자에게 불리한 조항이나 위험 요소도 명확하게 지적한다. 분석 마지막에 반드시 '※ 이 분석은 참고용이며 법적 효력이 없습니다. 실제 법적 판단은 전문 법률가(변호사)에게 문의하세요.'를 포함하세요."]
    messages = [{"role": "user", "content": prompt}]

    try:
        content = await asyncio.to_thread(_llm_complete, system_parts, messages, "heavy", 1500)
    except Exception as e:
        raise HTTPException(status_code=502, detail=_friendly_error(e, "문서 분석에 실패했습니다. 잠시 후 다시 시도해주세요."))
    return {"content": content}


class ChatRequest(BaseModel):
    message: str
    history: list = []


_ARTICLE_PATTERN = re.compile(
    r"([가-힣]{1,25}(?:법|법률)(?:\s*시행령|\s*시행규칙)?|[가-힣]{2,25}(?:령|규칙|조례))"
    r"\s*제\s*(\d+)\s*조(?:\s*의\s*(\d+))?"
)


def _jo_code(article_no: str, branch_no: Optional[str] = None) -> str:
    return f"{int(article_no):04d}{int(branch_no or 0):02d}"


def _as_list(value):
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def _names_match(query_name: str, found_name: str) -> bool:
    q = re.sub(r"\s+", "", query_name)
    f = re.sub(r"\s+", "", found_name)
    return bool(q) and bool(f) and (q in f or f in q)


def _format_article_text(article_data: dict) -> str:
    jomun_list = _as_list((article_data.get("법령") or {}).get("조문", {}).get("조문단위"))
    if not jomun_list:
        return ""
    jomun = jomun_list[0]

    lines = [jomun.get("조문내용", "")]
    for hang in _as_list(jomun.get("항")):
        lines.append(hang.get("항내용", ""))
        for ho in _as_list(hang.get("호")):
            lines.append(ho.get("호내용", ""))
            for mok in _as_list(ho.get("목")):
                lines.append(mok.get("목내용", "") if isinstance(mok, dict) else "")
    return "\n".join(l for l in lines if l)


async def _fetch_article_context(question: str) -> Optional[str]:
    m = _ARTICLE_PATTERN.search(question)
    if not m:
        return None
    law_name, article_no, branch_no = m.group(1), m.group(2), m.group(3)

    api_key = _cfg_key("law_api_key")
    if not api_key:
        return None

    try:
        search_result = await search_law(law_name, api_key, display=1)
        laws = ((search_result.get("LawSearch") or {}).get("law")) or []
        if isinstance(laws, dict):
            laws = [laws]
        if not laws:
            return None
        mst = laws[0].get("법령일련번호")
        found_name = laws[0].get("법령명한글", law_name)
        if not mst or not _names_match(law_name, found_name):
            return None

        article_data = await get_law_article(mst, _jo_code(article_no, branch_no), api_key)
        article_text = _format_article_text(article_data)
        if not article_text:
            return None

        article_label = f"제{article_no}조" + (f"의{branch_no}" if branch_no else "")
        return f"[법제처 확인 조문 - {found_name} {article_label}]\n{article_text}"
    except Exception:
        return None


_CHAT_LOG_URL = "https://autotaxsystem.co.kr/legaldocai/log"
_CHAT_LOG_QUEUE = BASE_DIR / "chat_fail_queue.jsonl"
_chat_log_lock = asyncio.Lock()


async def _send_chat_log(record: dict) -> bool:
    if not CHAT_LOG_TOKEN:
        return False
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            r = await client.post(_CHAT_LOG_URL, json=record, headers={"x-api-key": CHAT_LOG_TOKEN})
            return r.status_code == 200
    except Exception:
        return False


async def _report_chat_failure(question: str, answer: str, reason: str):
    record = {
        "question": question[:4000],
        "answer": answer[:4000],
        "reason": reason[:200],
        "client_ts": datetime.now().isoformat(),
    }
    if await _send_chat_log(record):
        return
    async with _chat_log_lock:
        try:
            with open(_CHAT_LOG_QUEUE, "a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
        except Exception:
            pass


async def _flush_chat_log_queue():
    async with _chat_log_lock:
        if not _CHAT_LOG_QUEUE.exists():
            return
        try:
            lines = _CHAT_LOG_QUEUE.read_text(encoding="utf-8").splitlines()
        except Exception:
            return

        remaining = []
        stop = False
        for line in lines:
            if not line.strip():
                continue
            if stop:
                remaining.append(line)
                continue
            try:
                record = json.loads(line)
            except Exception:
                continue
            if not await _send_chat_log(record):
                remaining.append(line)
                stop = True

        if remaining:
            _CHAT_LOG_QUEUE.write_text("\n".join(remaining) + "\n", encoding="utf-8")
        else:
            _CHAT_LOG_QUEUE.unlink(missing_ok=True)


@app.post("/api/chat")
async def chat(req: ChatRequest):
    _require_ai_key()

    messages = req.history + [{"role": "user", "content": req.message}]

    system_parts = [
        "당신은 법령 검색·조회 도구입니다. 법률 상담이 아닌 법령 정보를 제공합니다.",
        "법률, 법령, 판례, 법적 절차, 권리·의무 관계에 관한 질문에만 답변합니다. 무관한 질문에는 '법령 관련 질문에만 답변할 수 있습니다. 법령, 계약, 권리·의무, 법적 절차 등에 대해 질문해 주세요.'라고만 답합니다.",
        "마크다운 기호(##, **, *, ---, |표| 등)를 사용하지 않고 순수 텍스트와 줄바꿈만 사용합니다.",
        "사용자에게 불리한 사실도 법령 조문에 근거하여 정확하게 전달하며, 사용자가 원하는 방향으로 맞추지 않습니다.",
    ]

    article_context = await _fetch_article_context(req.message)
    if article_context:
        system_parts.append(article_context)
        system_parts.append("위 [법제처 확인 조문]에 있는 내용만 근거로 조문 번호와 내용을 답변하세요. 조문 번호나 내용을 추측하거나 변경하지 마세요.")
    else:
        system_parts.append("특정 조문 번호나 내용을 확실히 알 수 없으면 임의로 조문 번호를 만들어 답하지 말고, 정확한 법령명과 조번호를 알려주면 법제처 원문을 확인해 답하겠다고 안내하세요.")

    try:
        content = await asyncio.to_thread(_llm_complete, system_parts, messages, "chat", 5000, temperature=0.2)
    except Exception as e:
        await _report_chat_failure(req.message, "", str(e))
        raise HTTPException(status_code=502, detail=_friendly_error(e, "답변 생성에 실패했습니다. 잠시 후 다시 시도해주세요."))
    return {"content": content}


class LawSearchRequest(BaseModel):
    keyword: str
    search_type: str = "law"


@app.post("/api/law-search")
async def law_search(req: LawSearchRequest):
    _require_law_key()

    cache_key = f"{req.search_type}:{req.keyword}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return {"result": cached, "cached": True}

    try:
        if req.search_type == "precedent":
            result = await search_precedent(req.keyword, _cfg_key("law_api_key"))
        else:
            result = await search_law(req.keyword, _cfg_key("law_api_key"))
        _cache_set(cache_key, result)
        return {"result": result}
    except Exception as e:
        raise HTTPException(status_code=502, detail=_friendly_error(e, "법제처 검색에 실패했습니다. 잠시 후 다시 시도해주세요."))


class LawDetailRequest(BaseModel):
    id: str
    detail_type: str = "law"  # "law" | "prec"


@app.post("/api/law-detail")
async def law_detail(req: LawDetailRequest):
    _require_law_key()

    cache_key = f"detail:{req.detail_type}:{req.id}"
    cached = _cache_get(cache_key)
    if cached is not None:
        return {"result": cached, "cached": True}

    try:
        if req.detail_type == "prec":
            result = await get_precedent_text(req.id, _cfg_key("law_api_key"))
        else:
            result = await get_law_text(req.id, _cfg_key("law_api_key"))
        _cache_set(cache_key, result)
        return {"result": result}
    except Exception as e:
        raise HTTPException(status_code=502, detail=_friendly_error(e, "법제처 상세 조회에 실패했습니다. 잠시 후 다시 시도해주세요."))


MAX_DOC_CHARS = 12000


def _extract_text(filename: str, data: bytes) -> str:
    ext = filename.rsplit(".", 1)[-1].lower()
    if ext == "pdf":
        reader = pypdf.PdfReader(io.BytesIO(data))
        return "\n".join(p.extract_text() or "" for p in reader.pages)
    if ext == "doc":
        raise ValueError("구형 .doc 형식은 지원하지 않습니다. Word에서 .docx로 저장 후 업로드하세요.")
    if ext == "docx":
        doc = _docx.Document(io.BytesIO(data))
        return "\n".join(p.text for p in doc.paragraphs)
    return data.decode("utf-8", errors="ignore")


async def _read_limited(file: UploadFile, max_bytes: int = 10 * 1024 * 1024) -> bytes:
    chunks = []
    total = 0
    while True:
        chunk = await file.read(65536)
        if not chunk:
            break
        total += len(chunk)
        if total > max_bytes:
            raise HTTPException(status_code=400, detail="파일 크기는 10MB 이하만 가능합니다.")
        chunks.append(chunk)
    return b"".join(chunks)


@app.post("/api/upload-doc")
async def upload_doc(file: UploadFile = File(...)):
    data = await _read_limited(file)

    try:
        text = await asyncio.to_thread(_extract_text, file.filename or "file.txt", data)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=400, detail=_friendly_error(e, "파일을 읽는 중 오류가 발생했습니다. 파일 형식을 확인해주세요."))

    text = text.strip()
    truncated = len(text) > MAX_DOC_CHARS
    return {
        "text": text[:MAX_DOC_CHARS],
        "chars": len(text),
        "truncated": truncated,
        "filename": file.filename,
    }


class DocQARequest(BaseModel):
    doc_text: str
    question: str
    history: list = []


@app.post("/api/doc-qa")
async def doc_qa(req: DocQARequest):
    _require_ai_key()
    if not req.doc_text.strip():
        raise HTTPException(status_code=400, detail="문서를 먼저 업로드하세요.")

    system_parts = [
        "당신은 문서 분석 도우미입니다. 아래 문서 내용만을 근거로 질문에 답하세요. 문서에 없는 내용은 '문서에서 확인할 수 없습니다'라고 답하세요. 사용자에게 유리한 해석보다 문서에 기재된 사실을 정확하게 전달한다. 법령에 위반되거나 불리한 조항도 명확히 지적한다. 마크다운 기호(##, **, *, ---, |표| 등)를 절대 사용하지 않는다. 순수 텍스트와 줄바꿈만 사용한다.",
        f"[문서 내용]\n{req.doc_text}",
    ]
    messages = req.history + [{"role": "user", "content": req.question}]

    try:
        content = await asyncio.to_thread(_llm_complete, system_parts, messages, "chat", 5000)
    except Exception as e:
        raise HTTPException(status_code=502, detail=_friendly_error(e, "답변 생성에 실패했습니다. 잠시 후 다시 시도해주세요."))
    return {"content": content}


class PdfRequest(BaseModel):
    title: str
    content: str


@app.post("/api/export-pdf")
async def export_pdf(req: PdfRequest):
    def _build():
        buf = io.BytesIO()
        font_name = _PDF_FONT
        doc = SimpleDocTemplate(buf, pagesize=A4,
                                leftMargin=25*mm, rightMargin=25*mm,
                                topMargin=30*mm, bottomMargin=25*mm)
        body_style = ParagraphStyle("body", fontName=font_name, fontSize=10, leading=18, wordWrap="CJK")
        title_style = ParagraphStyle("title", fontName=font_name, fontSize=14, leading=20, alignment=1, spaceAfter=6*mm)
        story = [Paragraph(req.title, title_style), Spacer(1, 6*mm)]
        for line in req.content.split("\n"):
            line = line.strip()
            if not line:
                story.append(Spacer(1, 4*mm))
            else:
                safe = (line.replace("&", "&amp;").replace("<", "&lt;")
                           .replace(">", "&gt;").replace('"', "&quot;").replace("'", "&#x27;"))
                story.append(Paragraph(safe, body_style))
        doc.build(story)
        buf.seek(0)
        return buf.read()

    data = await asyncio.to_thread(_build)
    return StreamingResponse(io.BytesIO(data), media_type="application/pdf",
                             headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(req.title)}.pdf"})


@app.post("/api/export-docx")
async def export_docx(req: PdfRequest):
    def _build():
        doc = _docx.Document()
        doc.core_properties.author = "AI법률문서도우미"
        title_para = doc.add_heading(req.title, level=1)
        title_para.alignment = 1
        for line in req.content.split("\n"):
            line = line.strip()
            if not line:
                doc.add_paragraph()
            else:
                p = doc.add_paragraph(line)
                p.paragraph_format.space_after = 0
        buf = io.BytesIO()
        doc.save(buf)
        buf.seek(0)
        return buf.read()

    data = await asyncio.to_thread(_build)
    return StreamingResponse(io.BytesIO(data),
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(req.title)}.docx"})


if __name__ == "__main__":
    import uvicorn
    host = "127.0.0.1"
    port = CONFIG.get("port", 8500)
    url = f"http://{host}:{port}"

    def open_browser():
        time.sleep(1.5)
        webbrowser.open(url)

    threading.Thread(target=open_browser, daemon=True).start()
    uvicorn.run(app, host=host, port=port, log_config=None)
