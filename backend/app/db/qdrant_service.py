import time
from uuid import uuid4
from typing import Optional, List

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    PayloadSchemaType,
)

from app.core.config import (
    QDRANT_URL,
    QDRANT_API_KEY,
    QDRANT_HOST,
    QDRANT_PORT,
    COLLECTION_NAME,
)


class QdrantService:
    def __init__(self):
        if QDRANT_URL:
            self.client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
        else:
            self.client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)

    # ------------------------------------------------------------------
    # Collection lifecycle
    # ------------------------------------------------------------------

    def collection_exists(self) -> bool:
        collections = self.client.get_collections()
        names = [c.name for c in collections.collections]
        return COLLECTION_NAME in names

    def _ensure_payload_indexes(self) -> None:
        """Create keyword indexes required by Qdrant Cloud for filtered search."""
        for field_name in ("doc_id", "document", "session_id"):
            try:
                self.client.create_payload_index(
                    collection_name=COLLECTION_NAME,
                    field_name=field_name,
                    field_schema=PayloadSchemaType.KEYWORD,
                )
            except Exception:
                pass

    def create_collection(self, vector_size: int):
        """Creates the collection if missing and ensures filter payload indexes."""
        if not self.collection_exists():
            self.client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(
                    size=vector_size,
                    distance=Distance.COSINE,
                ),
            )
            print(f"Collection '{COLLECTION_NAME}' created.")
        self._ensure_payload_indexes()

    def reset_collection(self, vector_size: int):
        """
        Full wipe: deletes the entire collection (all documents, all users)
        and recreates it empty. Use for a hard reset of the whole system.
        """
        if self.collection_exists():
            self.client.delete_collection(collection_name=COLLECTION_NAME)
            print(f"Collection '{COLLECTION_NAME}' deleted.")
        self.client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE,
            ),
        )
        self._ensure_payload_indexes()
        print(f"Collection '{COLLECTION_NAME}' recreated (empty).")

    # ------------------------------------------------------------------
    # Insert
    # ------------------------------------------------------------------

    def insert_document(
        self,
        embeddings: List[list],
        chunks: List[str],
        filename: str,
        doc_id: Optional[str] = None,
        session_id: Optional[str] = None,
    ):
        """
        Inserts chunks for a single uploaded document identified by doc_id.
        """
        effective_doc_id = doc_id or str(uuid4())
        uploaded_at = time.time()
        points = []
        for idx, (vector, chunk) in enumerate(zip(embeddings, chunks)):
            payload = {
                "text": chunk,
                "source": filename,
                "chunk_index": idx,
                "document": filename,
                "doc_id": effective_doc_id,
                "uploaded_at": uploaded_at,
            }
            if session_id:
                payload["session_id"] = session_id

            points.append(
                PointStruct(
                    id=str(uuid4()),
                    vector=vector,
                    payload=payload,
                )
            )

        self.client.upsert(collection_name=COLLECTION_NAME, points=points)
        print(f"Inserted {len(points)} vectors for '{filename}' (doc_id={effective_doc_id}).")

    # ------------------------------------------------------------------
    # Delete (scoped)
    # ------------------------------------------------------------------

    def delete_document(self, filename: str):
        """Removes all chunks belonging to a specific document filename."""
        self.client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=Filter(
                must=[FieldCondition(key="document", match=MatchValue(value=filename))]
            ),
        )
        print(f"Deleted all chunks for document '{filename}'.")

    def delete_by_doc_id(self, doc_id: str):
        """Removes all chunks belonging to a specific doc_id."""
        self.client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=Filter(
                must=[FieldCondition(key="doc_id", match=MatchValue(value=doc_id))]
            ),
        )

    def delete_session(self, session_id: str):
        """Removes all chunks belonging to a specific session/user."""
        self.client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=Filter(
                must=[FieldCondition(key="session_id", match=MatchValue(value=session_id))]
            ),
        )
        print(f"Deleted all chunks for session '{session_id}'.")

    # ------------------------------------------------------------------
    # Latest document resolution & Search (scoped)
    # ------------------------------------------------------------------

    def _get_latest_field(self, field_name: str) -> Optional[str]:
        """Scrolls payloads to find the field value with the highest uploaded_at."""
        if not self.collection_exists():
            return None

        latest_value: Optional[str] = None
        latest_ts: float = -1.0
        offset = None

        while True:
            records, next_offset = self.client.scroll(
                collection_name=COLLECTION_NAME,
                scroll_filter=None,
                limit=500,
                offset=offset,
                with_payload=[field_name, "uploaded_at"],
                with_vectors=False,
            )
            for record in records:
                payload = record.payload or {}
                value = payload.get(field_name)
                if not value:
                    continue
                ts = float(payload.get("uploaded_at") or 0.0)
                if latest_value is None or ts >= latest_ts:
                    latest_ts = ts
                    latest_value = value

            if next_offset is None:
                break
            offset = next_offset

        return latest_value

    def get_latest_doc_id(self) -> Optional[str]:
        return self._get_latest_field("doc_id")

    def get_latest_document(self) -> Optional[str]:
        return self._get_latest_field("document")

    def search(
        self,
        query_vector: list,
        doc_id: Optional[str] = None,
        filename: Optional[str] = None,
        session_id: Optional[str] = None,
        limit: int = 5,
        score_threshold: Optional[float] = None,
    ):
        """
        Searches the collection, scoped by doc_id (preferred) or filename
        and optional session_id to prevent cross-document leakage.
        """
        conditions = []
        if doc_id:
            conditions.append(
                FieldCondition(key="doc_id", match=MatchValue(value=doc_id))
            )
        elif filename:
            conditions.append(
                FieldCondition(key="document", match=MatchValue(value=filename))
            )
        if session_id:
            conditions.append(
                FieldCondition(key="session_id", match=MatchValue(value=session_id))
            )

        query_filter = Filter(must=conditions) if conditions else None

        return self.client.search(
            collection_name=COLLECTION_NAME,
            query_vector=query_vector,
            query_filter=query_filter,
            limit=limit,
            with_payload=True,
            score_threshold=score_threshold,
        )


qdrant_service = QdrantService()
