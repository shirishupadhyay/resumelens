from typing import Optional
from pydantic import BaseModel


class QueryRequest(BaseModel):
    question: str
    doc_id: Optional[str] = None
    filename: Optional[str] = None
