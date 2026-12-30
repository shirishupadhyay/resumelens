from fastapi import APIRouter, HTTPException, Request

from app.core.config import ALLOW_LATEST_FALLBACK
from app.core.rate_limit import DailyQuotaExceededError, limiter
from app.models.request_models import QueryRequest
from app.services.retrieval_service import retrieval_service
from app.services.prompt_service import (
    build_prompt,
    is_small_talk,
    rewrite_followup_query,
)
from app.services.llm_service import llm_service

router = APIRouter()

ABSTENTION_MESSAGE = (
    "I couldn't find anything mentioning that in your uploaded resume. "
    "Try asking about a specific skill, experience, project, or section from your document."
)


@router.post("/chat")
@limiter.limit("10/minute")
async def chat(request: Request, payload: QueryRequest):
    small_talk = is_small_talk(payload.question)
    if not small_talk and not ALLOW_LATEST_FALLBACK and not payload.doc_id:
        raise HTTPException(
            status_code=400,
            detail="No active resume selected. Please upload a PDF resume first.",
        )

    history_dicts = [
        {"role": turn.role, "content": turn.content}
        for turn in (payload.history or [])
    ]

    if small_talk:
        search_query = payload.question
        chunks = []
    else:
        search_query = rewrite_followup_query(payload.question, history_dicts)
        try:
            chunks = retrieval_service.retrieve(
                search_query,
                doc_id=payload.doc_id,
                filename=payload.filename,
            )
        except Exception as exc:
            raise HTTPException(
                status_code=502,
                detail=f"Retrieval error: {exc}",
            ) from exc

        if not chunks:
            return {
                "question": payload.question,
                "answer": ABSTENTION_MESSAGE,
                "sources": [],
                "doc_id": payload.doc_id,
                "abstained": True,
                "rewritten_query": search_query if search_query != payload.question else None,
            }

    prompt = build_prompt(payload.question, chunks, history=history_dicts)
    try:
        answer = llm_service.generate(prompt)
    except DailyQuotaExceededError:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"LLM provider error: {exc}",
        ) from exc

    return {
        "question": payload.question,
        "answer": answer,
        "sources": [chunk["source"] for chunk in chunks],
        "doc_id": chunks[0].get("doc_id") if chunks else payload.doc_id,
        "abstained": False,
        "rewritten_query": search_query if search_query != payload.question else None,
    }
