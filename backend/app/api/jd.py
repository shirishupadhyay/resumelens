from typing import Optional
from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from app.core.config import ALLOW_LATEST_FALLBACK
from app.core.document_store import (
    get_document_text,
    get_latest_doc_id,
    get_latest_filename,
)
from app.core.rate_limit import DailyQuotaExceededError, limiter
from app.services.jd_service import run_jd_match

router = APIRouter()


class JDRequest(BaseModel):
    filename: Optional[str] = None
    doc_id: Optional[str] = None
    jd_text: str


@router.post("/jd/analyze")
@limiter.limit("10/minute")
async def analyze_jd(request: Request, payload: JDRequest):
    target_doc_id = payload.doc_id
    target_filename = payload.filename

    if not target_doc_id:
        if not ALLOW_LATEST_FALLBACK:
            raise HTTPException(
                status_code=400,
                detail="No active resume selected. Please upload a PDF resume first.",
            )
        if not target_filename:
            target_doc_id = get_latest_doc_id()
            target_filename = get_latest_filename()

    if not target_doc_id and not target_filename:
        raise HTTPException(
            status_code=404,
            detail="No uploaded resume found. Please upload a PDF first.",
        )

    resume_text = get_document_text(doc_id=target_doc_id, filename=target_filename)
    if resume_text is None:
        raise HTTPException(
            status_code=404,
            detail="Resume not found or expired. Please upload it again.",
        )
    try:
        result = run_jd_match(resume_text, payload.jd_text)
    except DailyQuotaExceededError:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    return result
