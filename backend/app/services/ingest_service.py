from uuid import uuid4

from app.services.pdf_service import extract_text
from app.services.chunk_service import chunk_text
from app.services.embedding_service import embedding_service
from app.db.qdrant_service import qdrant_service
from app.core.document_store import save_document_text


class IngestService:
    def process_document(
        self,
        pdf_path: str,
        filename: str,
    ):
        print("Step 1: Extracting text")
        text, pages = extract_text(pdf_path)

        if not text or not text.strip():
            raise ValueError(
                "No extractable text found in this PDF. Please upload a text-based PDF (not a scanned image)."
            )

        chunks = chunk_text(text)
        if not chunks:
            raise ValueError(
                "No text chunks could be created from this PDF."
            )

        doc_id = str(uuid4())
        save_document_text(filename, text, doc_id=doc_id)

        print(f"Step 2: Chunking ({len(chunks)} chunks)")
        print("Step 3: Generating embeddings")
        embeddings = embedding_service.embed_chunks(chunks)

        print("Step 4: Creating collection & payload indexes")
        qdrant_service.create_collection(
            embedding_service.embedding_dimension()
        )

        print("Step 5: Inserting vectors")
        qdrant_service.insert_document(
            embeddings,
            chunks,
            filename,
            doc_id=doc_id,
        )
        print("Done!")
        return {
            "doc_id": doc_id,
            "filename": filename,
            "pages": pages,
            "characters": len(text),
            "chunks": len(chunks),
            "status": "Stored successfully",
        }


ingest_service = IngestService()
