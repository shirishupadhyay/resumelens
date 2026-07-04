from pydantic import BaseModel


class UploadResponse(BaseModel):
    filename: str
    pages: int
    characters: int
    chunks: int
    status: str


class SearchResult(BaseModel):
    score: float
    text: str
    source: str


class QueryResponse(BaseModel):
    question: str
    results: list[SearchResult]
