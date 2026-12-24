from fastapi import APIRouter, HTTPException, Request

from app.core.config import ALLOW_LATEST_FALLBACK
from app.core.rate_limit import limiter
from app.models.request_models import QueryRequest
from app.models.response_models import QueryResponse
from app.services.retrieval_service import retrieval_service

router = APIRouter()


@router.post("/query", response_model=QueryResponse)
@limiter.limit("20/minute")
async def query_document(request: Request, payload: QueryRequest):
    if not ALLOW_LATEST_FALLBACK and not payload.doc_id:
        raise HTTPException(
            status_code=400,
            detail="doc_id is required.",
        )

    results = retrieval_service.retrieve(
        payload.question,
        doc_id=payload.doc_id,
        filename=payload.filename,
    )

    return QueryResponse(
        question=payload.question,
        results=results,
    )
