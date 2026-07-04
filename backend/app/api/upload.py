from pathlib import Path
import shutil

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.models.response_models import UploadResponse
from app.services.ingest_service import ingest_service

router = APIRouter()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)


@router.post(
    "/upload",
    response_model=UploadResponse
)
async def upload_pdf(
    file: UploadFile = File(...)
):

    # Validate file
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    # Save uploaded file
    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    # Process the document
    response = ingest_service.process_document(
        pdf_path=str(file_path),
        filename=file.filename
    )

    return UploadResponse(**response)
