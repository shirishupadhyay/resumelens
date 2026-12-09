from typing import Optional
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.core.document_store import (
    get_document_text,
    get_latest_doc_id,
    get_latest_filename,
)
from app.services.improve_service import run_resume_improve

router = APIRouter()


class ImproveRequest(BaseModel):
    doc_id: Optional[str] = None
    filename: Optional[str] = None


@router.post("/improve")
async def improve_resume(request: ImproveRequest = ImproveRequest()):
    identifier = (
        request.doc_id
        or request.filename
        or get_latest_doc_id()
        or get_latest_filename()
    )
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
        result = run_resume_improve(resume_text)
    except ValueError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    result["doc_id"] = request.doc_id or get_latest_doc_id()
    result["filename"] = request.filename or get_latest_filename()
    return result
