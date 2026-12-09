# app/core/document_store.py
"""Simple in-memory store for raw extracted text, keyed by doc_id and filename.
Swap for Redis/DB later if you need persistence across restarts."""

_text_by_doc_id: dict[str, str] = {}
_latest_doc_by_filename: dict[str, str] = {}
_latest_doc_id: str | None = None
_latest_filename: str | None = None


def save_document_text(filename: str, text: str, doc_id: str | None = None) -> None:
    """Persist extracted document text keyed by doc_id (and filename fallback)."""
    global _latest_doc_id, _latest_filename
    key = doc_id or filename
    _text_by_doc_id[key] = text
    _latest_doc_by_filename[filename] = key
    _latest_doc_id = doc_id
    _latest_filename = filename


def get_document_text(identifier: str) -> str | None:
    """Look up document text by doc_id first, then by latest filename."""
    if identifier in _text_by_doc_id:
        return _text_by_doc_id[identifier]
    mapped_id = _latest_doc_by_filename.get(identifier)
    if mapped_id:
        return _text_by_doc_id.get(mapped_id)
    return None


def get_latest_doc_id() -> str | None:
    return _latest_doc_id


def get_latest_filename() -> str | None:
    return _latest_filename
