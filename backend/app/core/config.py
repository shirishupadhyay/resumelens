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
# API Metadata
# -------------------------------------------------------

APP_NAME = "CareerGPT API"
APP_VERSION = "1.0.0"
DESCRIPTION = "CareerGPT Backend built with FastAPI."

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
# Hugging Face Configuration
# -------------------------------------------------------

LLM_PROVIDER = "huggingface"

LLM_API_KEY = os.getenv("HF_API_KEY")

LLM_MODEL = os.getenv(
    "HF_MODEL",
    "Qwen/Qwen2.5-7B-Instruct"
)
# -------------------------------------------------------
# Qdrant Configuration
# -------------------------------------------------------

QDRANT_HOST = "localhost"
QDRANT_PORT = 6333
COLLECTION_NAME = "career_documents"
