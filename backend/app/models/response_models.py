from typing import Optional
from pydantic import BaseModel


class UploadResponse(BaseModel):
    doc_id: str
    filename: str
    pages: int
    characters: int
    chunks: int
    status: str


class SearchResult(BaseModel):
    score: float
    text: str
    source: str
    doc_id: Optional[str] = None
    section: Optional[str] = None
    role_header: Optional[str] = None
    matched_snippet: Optional[str] = None
    parent_id: Optional[str] = None
    rrf_score: Optional[float] = None
    bm25_score: Optional[float] = None
    match_type: Optional[str] = None


class QueryResponse(BaseModel):
    question: str
    results: list[SearchResult]
