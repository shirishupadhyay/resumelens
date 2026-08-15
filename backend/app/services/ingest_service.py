from app.services.pdf_service import extract_text
from app.services.chunk_service import chunk_text
from app.services.embedding_service import embedding_service
from app.db.qdrant_service import qdrant_service
from app.core.document_store import save_document_text  # 👈 add this import

class IngestService:
    def process_document(
        self,
        pdf_path: str,
        filename: str
    ):
        print("Step 1: Extracting text")
        text, pages = extract_text(pdf_path)

        save_document_text(filename, text)  # 👈 add this line right here

        print("Step 2: Chunking")
        chunks = chunk_text(text)
        print(f"Chunks: {len(chunks)}")
        print("Step 3: Generating embeddings")
        embeddings = embedding_service.embed_chunks(chunks)
        print(f"Embeddings: {len(embeddings)}")
        print("Step 4: Creating collection")
        qdrant_service.create_collection(
            embedding_service.embedding_dimension()
        )
        print("Step 5: Inserting vectors")
        qdrant_service.insert_document(
            embeddings,
            chunks,
            filename
        )
        print("Done!")
        return {
            "filename": filename,
            "pages": pages,
            "characters": len(text),
            "chunks": len(chunks),
            "status": "Stored successfully"
        }

ingest_service = IngestService()
