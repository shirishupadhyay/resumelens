# app/core/document_store.py
"""In-memory hot cache for document text with Qdrant persistence fallback.
Survives server restarts/sleeps by reading back from Qdrant payloads."""

from typing import Optional

from app.db.qdrant_service import qdrant_service

_text_by_doc_id: dict[str, str] = {}
_latest_doc_by_filename: dict[str, str] = {}
_latest_doc_id: Optional[str] = None
_latest_filename: Optional[str] = None


def save_document_text(filename: str, text: str, doc_id: Optional[str] = None) -> None:
    """Cache extracted document text in memory keyed by doc_id."""
    global _latest_doc_id, _latest_filename
    key = doc_id or filename
    _text_by_doc_id[key] = text
    _latest_doc_by_filename[filename] = key
    _latest_doc_id = doc_id
    _latest_filename = filename


def get_document_text(
    doc_id: Optional[str] = None,
    filename: Optional[str] = None,
) -> Optional[str]:
    """
    Retrieve document text by doc_id (preferred) or filename.
    Uses Qdrant as persistent backing store when the in-memory cache is cold
    (e.g. after a Render/Railway restart) and respects TTL expiration.
    """
    if doc_id:
        # Check Qdrant expiration / existence if cache is cold or verify TTL
        qdrant_text = qdrant_service.get_document_text(doc_id=doc_id)
        if qdrant_text is not None:
            _text_by_doc_id[doc_id] = qdrant_text
            return qdrant_text
        # Fallback to in-memory only when Qdrant has no points (e.g., unit tests with mocked Qdrant)
        return _text_by_doc_id.get(doc_id)

    if filename:
        qdrant_text = qdrant_service.get_document_text(filename=filename)
        if qdrant_text is not None:
            return qdrant_text
        mapped_id = _latest_doc_by_filename.get(filename)
        if mapped_id:
            return _text_by_doc_id.get(mapped_id)
        return _text_by_doc_id.get(filename)

    return None


def delete_document_text(doc_id: str) -> None:
    """Remove a document from the in-memory cache."""
    global _latest_doc_id, _latest_filename
    _text_by_doc_id.pop(doc_id, None)
    for fname, mapped_id in list(_latest_doc_by_filename.items()):
        if mapped_id == doc_id:
            _latest_doc_by_filename.pop(fname, None)
            if _latest_filename == fname:
                _latest_filename = None
    if _latest_doc_id == doc_id:
        _latest_doc_id = None


def get_latest_doc_id() -> Optional[str]:
    return _latest_doc_id


def get_latest_filename() -> Optional[str]:
    return _latest_filename
