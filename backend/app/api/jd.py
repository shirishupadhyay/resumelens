# app/api/jd.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.core.document_store import get_document_text
from app.services.jd_service import run_jd_match

router = APIRouter()

class JDRequest(BaseModel):
    filename: str
    jd_text: str

@router.post("/jd/analyze")
async def analyze_jd(request: JDRequest):
    resume_text = get_document_text(request.filename)
    if resume_text is None:
        raise HTTPException(
            status_code=404,
            detail=f"No resume found for filename '{request.filename}'. Please upload it first."
        )
    try:
        result = run_jd_match(resume_text, request.jd_text)
    except ValueError as e:
        raise HTTPException(status_code=502, detail=str(e))

    return result
