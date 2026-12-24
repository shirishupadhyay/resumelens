"""
Application Configuration

All project constants should live here.
"""

import os
from pathlib import Path

from dotenv import load_dotenv

# -------------------------------------------------------
# Project Paths
# -------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# -------------------------------------------------------
# Environment & Security Mode
# -------------------------------------------------------

APP_ENV = os.getenv("APP_ENV", "development").lower()
IS_PRODUCTION = APP_ENV == "production"

_raw_latest_fallback = os.getenv("ALLOW_LATEST_FALLBACK")
if _raw_latest_fallback is None:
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
# Chunking Configuration
# -------------------------------------------------------

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# -------------------------------------------------------
# Embedding Configuration
# -------------------------------------------------------

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

# -------------------------------------------------------
# LLM Configuration (Groq / Hugging Face)
# -------------------------------------------------------

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "qwen/qwen3.8-27b")
GROQ_BASE_URL = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")

HF_API_KEY = os.getenv("HF_API_KEY")
HF_MODEL = os.getenv("HF_MODEL", "Qwen/Qwen2.5-7B-Instruct")

LLM_PROVIDER = os.getenv(
    "LLM_PROVIDER",
    "groq" if GROQ_API_KEY else "huggingface",
).lower()

if LLM_PROVIDER == "groq":
    LLM_API_KEY = GROQ_API_KEY
    LLM_MODEL = GROQ_MODEL
else:
    LLM_API_KEY = HF_API_KEY
    LLM_MODEL = HF_MODEL

# -------------------------------------------------------
# Qdrant Configuration (local host/port or Qdrant Cloud URL)
# -------------------------------------------------------

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
QDRANT_HOST = os.getenv("QDRANT_HOST", "localhost")
QDRANT_PORT = int(os.getenv("QDRANT_PORT", "6333"))
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION", "career_documents")

# -------------------------------------------------------
# Upload, Privacy TTL, Rate Limiting & CORS Configuration
# -------------------------------------------------------

MAX_UPLOAD_BYTES = 5 * 1024 * 1024  # 5 MB
DOC_TTL_HOURS = float(os.getenv("DOC_TTL_HOURS", "24"))
DOC_TTL_SECONDS = DOC_TTL_HOURS * 3600

DAILY_LLM_CAP = int(os.getenv("DAILY_LLM_CAP", "500"))

_raw_cors = os.getenv("CORS_ORIGINS", "")
CORS_ORIGINS = [origin.strip() for origin in _raw_cors.split(",") if origin.strip()] or ["*"]
