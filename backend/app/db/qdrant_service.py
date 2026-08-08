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
)

from app.core.config import (
    QDRANT_HOST,
    QDRANT_PORT,
    COLLECTION_NAME
)


class QdrantService:
    def __init__(self):
        self.client = QdrantClient(
            host=QDRANT_HOST,
            port=QDRANT_PORT
        )

    # ------------------------------------------------------------------
    # Collection lifecycle
    # ------------------------------------------------------------------

    def collection_exists(self) -> bool:
        collections = self.client.get_collections()
        names = [c.name for c in collections.collections]
        return COLLECTION_NAME in names

    def create_collection(self, vector_size: int):
        """Creates the collection only if it doesn't already exist."""
        if self.collection_exists():
            print(f"Collection '{COLLECTION_NAME}' already exists.")
            return
        self.client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE
            )
        )
        print(f"Collection '{COLLECTION_NAME}' created.")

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
                distance=Distance.COSINE
            )
        )
        print(f"Collection '{COLLECTION_NAME}' recreated (empty).")

    # ------------------------------------------------------------------
    # Insert
    # ------------------------------------------------------------------

    def insert_document(
        self,
        embeddings: List[list],
        chunks: List[str],
        filename: str,
        session_id: Optional[str] = None
    ):
        """
        Inserts chunks for a single document. Pass session_id / user_id
        if you need per-user isolation on top of per-document isolation.
        """
        points = []
        for idx, (vector, chunk) in enumerate(zip(embeddings, chunks)):
            payload = {
                "text": chunk,
                "source": filename,
                "chunk_index": idx,
                "document": filename,
            }
            if session_id:
                payload["session_id"] = session_id

            points.append(
                PointStruct(
                    id=str(uuid4()),
                    vector=vector,
                    payload=payload
                )
            )

        self.client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )
        print(f"Inserted {len(points)} vectors for '{filename}'.")

    # ------------------------------------------------------------------
    # Delete (scoped)
    # ------------------------------------------------------------------

    def delete_document(self, filename: str):
        """Removes all chunks belonging to a specific document."""
        self.client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=Filter(
                must=[FieldCondition(key="document", match=MatchValue(value=filename))]
            )
        )
        print(f"Deleted all chunks for document '{filename}'.")

    def delete_session(self, session_id: str):
        """Removes all chunks belonging to a specific session/user."""
        self.client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=Filter(
                must=[FieldCondition(key="session_id", match=MatchValue(value=session_id))]
            )
        )
        print(f"Deleted all chunks for session '{session_id}'.")

    # ------------------------------------------------------------------
    # Search (scoped)
    # ------------------------------------------------------------------

    def search(
        self,
        query_vector: list,
        filename: Optional[str] = None,
        session_id: Optional[str] = None,
        limit: int = 5,
        score_threshold: Optional[float] = None
    ):
        """
        Searches the collection. Pass filename and/or session_id to scope
        results to a specific document / user, preventing cross-document
        or cross-user leakage.
        """
        conditions = []
        if filename:
            conditions.append(
                FieldCondition(key="document", match=MatchValue(value=filename))
            )
        if session_id:
            conditions.append(
                FieldCondition(key="session_id", match=MatchValue(value=session_id))
            )

        query_filter = Filter(must=conditions) if conditions else None

        results = self.client.search(
            collection_name=COLLECTION_NAME,
            query_vector=query_vector,
            query_filter=query_filter,
            limit=limit,
            with_payload=True,
            score_threshold=score_threshold
        )
        return results


qdrant_service = QdrantService()
