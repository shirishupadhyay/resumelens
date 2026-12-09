from typing import Optional

from app.core.document_store import get_latest_doc_id, get_latest_filename
from app.services.embedding_service import embedding_service
from app.db.qdrant_service import qdrant_service


class RetrievalService:

    def retrieve(
        self,
        question: str,
        top_k: int = 5,
        doc_id: Optional[str] = None,
        filename: Optional[str] = None,
    ):
        target_doc_id = doc_id or (
            None if filename else (get_latest_doc_id() or qdrant_service.get_latest_doc_id())
        )
        target_filename = filename or (
            None if target_doc_id else (get_latest_filename() or qdrant_service.get_latest_document())
        )

        if not target_doc_id and not target_filename:
            return []

        print("\nGenerating query embedding...")
        query_embedding = embedding_service.embed_chunks([question])[0]

        scope_label = f"doc_id={target_doc_id}" if target_doc_id else f"filename={target_filename}"
        print(f"Searching Qdrant ({scope_label})...")

        results = qdrant_service.search(
            query_embedding,
            doc_id=target_doc_id,
            filename=target_filename,
            limit=top_k,
        )

        output = []
        for result in results:
            output.append(
                {
                    "score": round(result.score, 4),
                    "text": result.payload["text"],
                    "source": result.payload["source"],
                    "doc_id": result.payload.get("doc_id"),
                }
            )
        return output


retrieval_service = RetrievalService()
