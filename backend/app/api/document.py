from fastapi import APIRouter, HTTPException, Request

from app.core.document_store import delete_document_text
from app.core.rate_limit import limiter
from app.db.qdrant_service import qdrant_service

router = APIRouter()


@router.get("/document/{doc_id}")
@limiter.limit("30/minute")
async def get_document_status(request: Request, doc_id: str):
    metadata = qdrant_service.get_document_metadata(doc_id)
    if not metadata:
        raise HTTPException(
            status_code=404,
            detail="Document not found or expired.",
        )
    return metadata


@router.delete("/document/{doc_id}")
@limiter.limit("20/minute")
async def delete_document(request: Request, doc_id: str):
    qdrant_service.delete_by_doc_id(doc_id)
    delete_document_text(doc_id)
    return {
        "status": "deleted",
        "doc_id": doc_id,
    }
