from typing import Optional

from app.core.config import ALLOW_LATEST_FALLBACK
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
        target_doc_id = doc_id
        target_filename = filename

        if not target_doc_id and not target_filename:
            if not ALLOW_LATEST_FALLBACK:
                return []
            target_doc_id = get_latest_doc_id() or qdrant_service.get_latest_doc_id()
            if not target_doc_id:
                target_filename = get_latest_filename() or qdrant_service.get_latest_document()

        if not target_doc_id and not target_filename:
            return []

        query_embedding = embedding_service.embed_chunks([question])[0]

        # Fetch extra child hits so deduplicating into parent blocks still yields up to top_k distinct blocks
        child_limit = max(top_k * 2, top_k)
        results = qdrant_service.search(
            query_embedding,
            doc_id=target_doc_id,
            filename=target_filename,
            limit=child_limit,
        )

        output = []
        seen_parents: set[str] = set()

        for result in results:
            payload = result.payload or {}
            parent_id = payload.get("parent_id")
            parent_text = payload.get("parent_text")
            child_text = payload.get("text", "")

            if parent_id:
                if parent_id in seen_parents:
                    continue
                seen_parents.add(parent_id)

            output.append(
                {
                    "score": round(result.score, 4),
                    "text": parent_text or child_text,
                    "source": payload["source"],
                    "doc_id": payload.get("doc_id"),
                    "section": payload.get("section"),
                    "role_header": payload.get("role_header"),
                    "matched_snippet": payload.get("raw_text") or child_text,
                    "parent_id": parent_id,
                }
            )
            if len(output) >= top_k:
                break

        return output


retrieval_service = RetrievalService()
