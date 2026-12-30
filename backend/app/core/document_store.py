# app/core/document_store.py
"""In-memory hot cache for document text & chunks with Qdrant persistence fallback.
Survives server restarts/sleeps by reading back from Qdrant payloads."""

from typing import Optional

from app.db.qdrant_service import qdrant_service

_text_by_doc_id: dict[str, str] = {}
_chunks_by_doc_id: dict[str, list[dict]] = {}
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


def save_document_chunks(doc_id: str, chunk_records: list[dict], filename: str = "resume.pdf") -> None:
    """Cache structured chunk records in memory keyed by doc_id."""
    _chunks_by_doc_id[doc_id] = [
        {
            **rec,
            "source": rec.get("source") or filename,
            "doc_id": doc_id,
            "chunk_index": idx,
        }
        for idx, rec in enumerate(chunk_records)
    ]


def get_document_chunks(
    doc_id: Optional[str] = None,
    filename: Optional[str] = None,
) -> list[dict]:
    """Return cached chunks for doc_id, falling back to Qdrant on cold cache."""
    if doc_id and doc_id in _chunks_by_doc_id:
        return _chunks_by_doc_id[doc_id]

    chunks = qdrant_service.get_document_chunks(doc_id=doc_id, filename=filename)
    if chunks and doc_id:
        _chunks_by_doc_id[doc_id] = chunks
    return chunks


def get_document_text(
    doc_id: Optional[str] = None,
    filename: Optional[str] = None,
) -> Optional[str]:
    """
    Retrieve document text by doc_id (preferred) or filename.
    Uses in-memory cache first, then Qdrant as persistent backing store.
    """
    if doc_id:
        cached = _text_by_doc_id.get(doc_id)
        if cached is not None:
            return cached
        qdrant_text = qdrant_service.get_document_text(doc_id=doc_id)
        if qdrant_text is not None:
            _text_by_doc_id[doc_id] = qdrant_text
            return qdrant_text
        return None

    if filename:
        mapped_id = _latest_doc_by_filename.get(filename)
        if mapped_id and mapped_id in _text_by_doc_id:
            return _text_by_doc_id[mapped_id]
        if filename in _text_by_doc_id:
            return _text_by_doc_id[filename]
        qdrant_text = qdrant_service.get_document_text(filename=filename)
        if qdrant_text is not None:
            return qdrant_text
        return None

    return None


def delete_document_text(doc_id: str) -> None:
    """Remove a document from the in-memory caches."""
    global _latest_doc_id, _latest_filename
    _text_by_doc_id.pop(doc_id, None)
    _chunks_by_doc_id.pop(doc_id, None)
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
