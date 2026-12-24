import json
import time
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, patch

import pymupdf as fitz
import pytest
from fastapi.testclient import TestClient

from app.core import document_store
from app.core.rate_limit import DailyLLMQuota, DailyQuotaExceededError, daily_llm_quota, limiter
from app.db.qdrant_service import QdrantService
from app.main import app


@pytest.fixture(autouse=True)
def reset_state():
    limiter.reset()
    daily_llm_quota.reset()
    document_store._text_by_doc_id.clear()
    document_store._latest_doc_by_filename.clear()
    document_store._latest_doc_id = None
    document_store._latest_filename = None
    yield
    limiter.reset()
    daily_llm_quota.reset()


def _make_pdf_bytes(text: str | None) -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    if text:
        page.insert_text((72, 72), text)
    data = doc.tobytes()
    doc.close()
    return data


def test_production_strict_doc_id_isolation():
    client = TestClient(app)

    with patch("app.api.chat.ALLOW_LATEST_FALLBACK", False), \
         patch("app.api.query.ALLOW_LATEST_FALLBACK", False), \
         patch("app.api.jd.ALLOW_LATEST_FALLBACK", False), \
         patch("app.api.improve.ALLOW_LATEST_FALLBACK", False), \
         patch("app.services.retrieval_service.ALLOW_LATEST_FALLBACK", False):

        # Resume question without doc_id is blocked in production
        r = client.post("/api/chat", json={"question": "What Python projects did I build?"})
        assert r.status_code == 400

        # Direct query without doc_id is blocked
        r = client.post("/api/query", json={"question": "Python"})
        assert r.status_code == 400

        # JD analyze & improve without doc_id are blocked even if filename is given
        r = client.post("/api/jd/analyze", json={"filename": "other.pdf", "jd_text": "Python FastAPI"})
        assert r.status_code == 400

        r = client.post("/api/improve", json={"filename": "other.pdf"})
        assert r.status_code == 400

        # Small talk still works without doc_id
        with patch("app.api.chat.llm_service") as mock_llm:
            mock_llm.generate.return_value = "Hi! Upload a PDF to get started."
            r = client.post("/api/chat", json={"question": "hello"})
            assert r.status_code == 200
            assert "Upload a PDF" in r.json()["answer"]


def test_upload_validation_and_disk_cleanup():
    client = TestClient(app)

    # Non-PDF rejected
    r = client.post("/api/upload", files={"file": ("notes.txt", b"hello", "text/plain")})
    assert r.status_code == 400

    # > 5 MB rejected
    big = b"%PDF-1.4\n" + (b"0" * (5 * 1024 * 1024 + 10))
    r = client.post("/api/upload", files={"file": ("big.pdf", big, "application/pdf")})
    assert r.status_code == 413

    # Corrupt PDF rejected
    r = client.post("/api/upload", files={"file": ("fake.pdf", b"not a pdf", "application/pdf")})
    assert r.status_code == 400

    # Blank PDF rejected
    r = client.post("/api/upload", files={"file": ("blank.pdf", _make_pdf_bytes(None), "application/pdf")})
    assert r.status_code == 400
    assert "No extractable text" in r.json()["detail"]

    # Valid upload succeeds and removes raw PDF from disk immediately
    valid_bytes = _make_pdf_bytes("Experienced Python FastAPI and PostgreSQL engineer.")
    with patch("app.services.ingest_service.embedding_service") as emb, \
         patch("app.services.ingest_service.qdrant_service") as qd:
        emb.embedding_dimension.return_value = 384
        emb.embed_chunks.return_value = [[0.1] * 384]
        r = client.post("/api/upload", files={"file": ("ephemeral_check.pdf", valid_bytes, "application/pdf")})
        assert r.status_code == 200
        assert r.json()["doc_id"]
        assert not Path("uploads/ephemeral_check.pdf").exists()


def test_qdrant_persistence_and_ttl_expiry():
    qs = QdrantService.__new__(QdrantService)
    qs.client = MagicMock()
    qs._last_cleanup_at = 0.0
    qs.client.get_collections.return_value = SimpleNamespace(
        collections=[SimpleNamespace(name="career_documents")]
    )

    future_ts = time.time() + 3600
    qs.client.scroll.return_value = (
        [
            SimpleNamespace(
                payload={
                    "doc_id": "doc-persist-1",
                    "document": "resume.pdf",
                    "chunk_index": 0,
                    "text": "Python FastAPI",
                    "full_text": "Full persisted resume text for Python FastAPI.",
                    "expires_at": future_ts,
                }
            )
        ],
        None,
    )

    meta = qs.get_document_metadata("doc-persist-1")
    assert meta is not None
    assert meta["filename"] == "resume.pdf"
    assert qs.get_document_text(doc_id="doc-persist-1") == "Full persisted resume text for Python FastAPI."

    # Expired document returns None and deletes vectors
    expired_ts = time.time() - 10
    qs.client.scroll.return_value = (
        [
            SimpleNamespace(
                payload={
                    "doc_id": "doc-expired",
                    "document": "old.pdf",
                    "chunk_index": 0,
                    "text": "Old text",
                    "expires_at": expired_ts,
                }
            )
        ],
        None,
    )
    assert qs.get_document_metadata("doc-expired") is None
    qs.client.delete.assert_called()


def test_document_status_and_delete_endpoint():
    client = TestClient(app)

    with patch("app.api.document.qdrant_service") as mock_qd:
        mock_qd.get_document_metadata.return_value = {
            "doc_id": "doc-123",
            "filename": "resume.pdf",
            "chunks": 4,
            "expires_at": time.time() + 3600,
        }
        r = client.get("/api/document/doc-123")
        assert r.status_code == 200
        assert r.json()["chunks"] == 4

        document_store.save_document_text("resume.pdf", "text", doc_id="doc-123")
        r = client.delete("/api/document/doc-123")
        assert r.status_code == 200
        mock_qd.delete_by_doc_id.assert_called_once_with("doc-123")
        assert document_store.get_latest_doc_id() is None


def test_rate_limiting_and_daily_quota():
    client = TestClient(app)

    # slowapi limit on /api/upload is 5/minute
    for i in range(5):
        r = client.post("/api/upload", files={"file": (f"bad_{i}.txt", b"x", "text/plain")})
        assert r.status_code == 400
    r = client.post("/api/upload", files={"file": ("bad_6.txt", b"x", "text/plain")})
    assert r.status_code == 429

    # DailyLLMQuota cap triggers 429
    quota = DailyLLMQuota(daily_cap=2)
    quota.check_and_increment()
    quota.check_and_increment()
    with pytest.raises(DailyQuotaExceededError):
        quota.check_and_increment()
