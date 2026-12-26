"""
Application Configuration

All project constants and environment variable bindings live here.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# -------------------------------------------------------
# Project Paths
# -------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Load local .env for development (no-op in Railway/Docker when env vars are injected)
load_dotenv(BASE_DIR / ".env")

UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# -------------------------------------------------------
# Environment & Security Mode (auto-detects Railway as production)
# -------------------------------------------------------

_default_env = "production" if os.getenv("RAILWAY_ENVIRONMENT") else "development"
APP_ENV = (os.getenv("APP_ENV") or _default_env).strip().lower()
IS_PRODUCTION = APP_ENV == "production"

_raw_latest_fallback = os.getenv("ALLOW_LATEST_FALLBACK")
if _raw_latest_fallback is None or not _raw_latest_fallback.strip():
    ALLOW_LATEST_FALLBACK = not IS_PRODUCTION
else:
    ALLOW_LATEST_FALLBACK = _raw_latest_fallback.strip().lower() == "true"

# -------------------------------------------------------
# API Metadata
# -------------------------------------------------------

APP_NAME = "Resume Lens API"
APP_VERSION = "1.0.0"
DESCRIPTION = "Resume Lens Backend built with FastAPI."

# -------------------------------------------------------
# Chunking & Embedding Configuration
# -------------------------------------------------------

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
EMBEDDING_MODEL = (os.getenv("EMBEDDING_MODEL") or "BAAI/bge-small-en-v1.5").strip()

# -------------------------------------------------------
# LLM Configuration (Groq / Hugging Face)
# -------------------------------------------------------

GROQ_API_KEY = os.getenv("GROQ_API_KEY") or None
GROQ_MODEL = (os.getenv("GROQ_MODEL") or "qwen/qwen3.8-27b").strip()
GROQ_BASE_URL = (os.getenv("GROQ_BASE_URL") or "https://api.groq.com/openai/v1").strip()

HF_API_KEY = os.getenv("HF_API_KEY") or None
HF_MODEL = (os.getenv("HF_MODEL") or "Qwen/Qwen2.5-7B-Instruct").strip()

LLM_PROVIDER = (
    os.getenv("LLM_PROVIDER") or ("groq" if GROQ_API_KEY else "huggingface")
).strip().lower()

if LLM_PROVIDER == "groq":
    LLM_API_KEY = GROQ_API_KEY
    LLM_MODEL = GROQ_MODEL
else:
    LLM_API_KEY = HF_API_KEY
    LLM_MODEL = HF_MODEL

# -------------------------------------------------------
# Qdrant Configuration (local host/port or Qdrant Cloud URL)
# -------------------------------------------------------

QDRANT_URL = (os.getenv("QDRANT_URL") or "").strip() or None
QDRANT_API_KEY = (os.getenv("QDRANT_API_KEY") or "").strip() or None
QDRANT_HOST = (os.getenv("QDRANT_HOST") or "localhost").strip()
QDRANT_PORT = int((os.getenv("QDRANT_PORT") or "6333").strip())
COLLECTION_NAME = (os.getenv("QDRANT_COLLECTION") or "career_documents").strip()

# -------------------------------------------------------
# Upload, Privacy TTL, Rate Limiting & CORS Configuration
# -------------------------------------------------------

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB
DOC_TTL_HOURS = float((os.getenv("DOC_TTL_HOURS") or "24").strip())
DOC_TTL_SECONDS = DOC_TTL_HOURS * 3600

DAILY_LLM_CAP = int((os.getenv("DAILY_LLM_CAP") or "500").strip())

_raw_cors = os.getenv("CORS_ORIGINS", "")
_cors_list = [origin.strip().rstrip("/") for origin in _raw_cors.split(",") if origin.strip()]

_frontend_url = (os.getenv("FRONTEND_URL") or "").strip().rstrip("/")
if _frontend_url and _frontend_url not in _cors_list:
    _cors_list.append(_frontend_url)

CORS_ORIGINS = _cors_list or ["*"]
