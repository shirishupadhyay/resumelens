from fastapi import APIRouter, HTTPException, Request

from app.core.config import ALLOW_LATEST_FALLBACK
from app.core.rate_limit import limiter
from app.models.request_models import QueryRequest
from app.services.retrieval_service import retrieval_service
from app.services.prompt_service import build_prompt, is_small_talk
from app.services.llm_service import llm_service

router = APIRouter()


@router.post("/chat")
@limiter.limit("10/minute")
async def chat(request: Request, payload: QueryRequest):
    small_talk = is_small_talk(payload.question)
    if not small_talk and not ALLOW_LATEST_FALLBACK and not payload.doc_id:
        raise HTTPException(
            status_code=400,
            detail="No active resume selected. Please upload a PDF resume first.",
        )

    chunks = (
        []
        if small_talk
        else retrieval_service.retrieve(
            payload.question,
            doc_id=payload.doc_id,
            filename=payload.filename,
        )
    )
    prompt = build_prompt(payload.question, chunks)
    answer = llm_service.generate(prompt)

    return {
        "question": payload.question,
        "answer": answer,
        "sources": [chunk["source"] for chunk in chunks],
        "doc_id": chunks[0].get("doc_id") if chunks else payload.doc_id,
    }
