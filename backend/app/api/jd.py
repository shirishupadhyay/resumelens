from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.document_store import get_document_text, get_latest_doc_id, get_latest_filename
from app.services.jd_service import run_jd_match

router = APIRouter()


class JDRequest(BaseModel):
    filename: Optional[str] = None
    doc_id: Optional[str] = None
    jd_text: str


@router.post("/jd/analyze")
async def analyze_jd(request: JDRequest):
    identifier = request.doc_id or request.filename or get_latest_doc_id() or get_latest_filename()
    if not identifier:
        raise HTTPException(
            status_code=404,
            detail="No uploaded resume found. Please upload a PDF first.",
        )

    resume_text = get_document_text(identifier)
    if resume_text is None:
        raise HTTPException(
            status_code=404,
            detail=f"No resume found for '{identifier}'. Please upload it first.",
        )
    try:
        result = run_jd_match(resume_text, request.jd_text)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))

    return result
