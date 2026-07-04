from pathlib import Path
import shutil

from fastapi import APIRouter
from fastapi import UploadFile
from fastapi import File

from app.services.pdf_service import extract_text
from app.services.chunk_service import chunk_text


router = APIRouter()


UPLOAD_DIR = Path("uploads")

UPLOAD_DIR.mkdir(exist_ok=True)


@router.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):

    file_path = UPLOAD_DIR / file.filename

    with open(file_path, "wb") as buffer:

        shutil.copyfileobj(
            file.file,
            buffer
        )

    text, pages = extract_text(str(file_path))

    chunks = chunk_text(text)

    return {

        "filename": file.filename,

        "pages": pages,

        "characters": len(text),

        "chunks": len(chunks),

        "sample_chunk": chunks[0] if chunks else ""

    }


#git commit -m "feat: implement PDF extraction and text chunking"
