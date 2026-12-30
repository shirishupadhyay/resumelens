from uuid import uuid4

from app.services.pdf_service import extract_text
from app.services.chunk_service import build_resume_chunks
from app.services.embedding_service import embedding_service
from app.db.qdrant_service import qdrant_service
from app.core.document_store import save_document_chunks, save_document_text


class IngestService:
    def process_document(
        self,
        pdf_path: str,
        filename: str,
    ):
        text, pages = extract_text(pdf_path)

        if not text or not text.strip():
            raise ValueError(
                "No extractable text found in this PDF. Please upload a text-based PDF (not a scanned image)."
            )

        chunk_records = build_resume_chunks(text)
        if not chunk_records:
            raise ValueError(
                "No text chunks could be created from this PDF."
            )

        doc_id = str(uuid4())
        save_document_text(filename, text, doc_id=doc_id)
        save_document_chunks(doc_id, chunk_records, filename=filename)

        embeddings = embedding_service.embed_chunks(
            [record["text"] for record in chunk_records]
        )

        qdrant_service.create_collection(
            embedding_service.embedding_dimension()
        )
        qdrant_service.cleanup_expired_documents()
        qdrant_service.insert_document(
            embeddings,
            chunk_records,
            filename,
            doc_id=doc_id,
            full_text=text,
        )
        return {
            "doc_id": doc_id,
            "filename": filename,
            "pages": pages,
            "characters": len(text),
            "chunks": len(chunk_records),
            "status": "Stored successfully",
        }


ingest_service = IngestService()
