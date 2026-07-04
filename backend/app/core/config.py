"""
Application Configuration

All project constants should live here.
"""

from pathlib import Path

# -------------------------------------------------------
# Project Paths
# -------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent.parent

UPLOAD_DIR = BASE_DIR / "uploads"

UPLOAD_DIR.mkdir(
    exist_ok=True
)

# -------------------------------------------------------
# Chunking Configuration
# -------------------------------------------------------

CHUNK_SIZE = 500
CHUNK_OVERLAP = 50

# -------------------------------------------------------
# Embedding Model
# -------------------------------------------------------

EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"

# -------------------------------------------------------
# Qdrant Configuration
# -------------------------------------------------------

QDRANT_HOST = "localhost"

QDRANT_PORT = 6333

COLLECTION_NAME = "career_documents"

# -------------------------------------------------------
# API Metadata
# -------------------------------------------------------

APP_NAME = "CareerGPT API"

APP_VERSION = "1.0.0"

DESCRIPTION = (
    "CareerGPT Backend built with FastAPI."
)
