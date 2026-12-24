from pathlib import Path

from fastapi import APIRouter, UploadFile, File, HTTPException, Request

from app.core.config import MAX_UPLOAD_BYTES, UPLOAD_DIR
from app.core.rate_limit import limiter
from app.models.response_models import UploadResponse
from app.services.ingest_service import ingest_service

router = APIRouter()


@router.post("/upload", response_model=UploadResponse)
@limiter.limit("5/minute")
async def upload_pdf(request: Request, file: UploadFile = File(...)):
    safe_filename = Path(file.filename or "").name
    if not safe_filename or Path(safe_filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed.",
        )

    if file.content_type and file.content_type not in (
        "application/pdf",
        "application/x-pdf",
        "application/octet-stream",
    ):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed.",
        )

    content = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(content) > MAX_UPLOAD_BYTES:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 5 MB size limit.",
        )

    if not content or not content.lstrip().startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid or empty PDF file.",
        )

    file_path = UPLOAD_DIR / safe_filename
    file_path.write_bytes(content)

    try:
        response = ingest_service.process_document(
            pdf_path=str(file_path),
            filename=safe_filename,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=f"Could not read PDF file: {exc}",
        ) from exc
    finally:
        # Never retain raw resume PDFs on disk after ingestion
        file_path.unlink(missing_ok=True)

    return UploadResponse(**response)
