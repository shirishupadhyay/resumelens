from typing import Literal, Optional
from pydantic import BaseModel


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str


class QueryRequest(BaseModel):
    question: str
    doc_id: Optional[str] = None
    filename: Optional[str] = None
    history: list[ChatTurn] = []
