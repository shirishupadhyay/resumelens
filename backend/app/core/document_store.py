# app/core/document_store.py
"""Simple in-memory store for raw extracted text, keyed by filename.
Swap for Redis/DB later if you need persistence across restarts."""

_document_text: dict[str, str] = {}

def save_document_text(filename: str, text: str) -> None:
    _document_text[filename] = text

def get_document_text(filename: str) -> str | None:
    return _document_text.get(filename)
