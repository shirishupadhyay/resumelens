from pathlib import Path
import shutil

from fastapi import APIRouter, UploadFile, File, HTTPException

from app.models.response_models import UploadResponse
from app.services.pdf_service import extract_text
from app.services.chunk_service import chunk_text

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

    if not file.filename.endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed."
        )

    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(
            file.file,
            buffer
        )

    text, pages = extract_text(
        str(file_path)
    )

    chunks = chunk_text(text)

    return UploadResponse(
        filename=file.filename,
        pages=pages,
        characters=len(text),
        chunks=len(chunks)
    )
