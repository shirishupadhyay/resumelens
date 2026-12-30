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
    Range,
)

from app.core.config import (
    QDRANT_URL,
    QDRANT_API_KEY,
    QDRANT_HOST,
    QDRANT_PORT,
    COLLECTION_NAME,
    DOC_TTL_SECONDS,
)


class QdrantService:
    def __init__(self):
        if QDRANT_URL:
            self.client = QdrantClient(url=QDRANT_URL, api_key=QDRANT_API_KEY)
        else:
            self.client = QdrantClient(host=QDRANT_HOST, port=QDRANT_PORT)
        self._last_cleanup_at: float = 0.0

    # ------------------------------------------------------------------
    # Collection lifecycle
    # ------------------------------------------------------------------

    def collection_exists(self) -> bool:
        collections = self.client.get_collections()
        names = [c.name for c in collections.collections]
        return COLLECTION_NAME in names

    def _ensure_payload_indexes(self) -> None:
        """Create keyword/range indexes required by Qdrant Cloud for filtered search & TTL."""
        for field_name in ("doc_id", "document", "session_id"):
            try:
                self.client.create_payload_index(
                    collection_name=COLLECTION_NAME,
                    field_name=field_name,
                    field_schema=PayloadSchemaType.KEYWORD,
                )
            except Exception:
                pass
        try:
            self.client.create_payload_index(
                collection_name=COLLECTION_NAME,
                field_name="expires_at",
                field_schema=PayloadSchemaType.FLOAT,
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
        """Full wipe: deletes the entire collection and recreates it empty."""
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
    # TTL cleanup
    # ------------------------------------------------------------------

    def cleanup_expired_documents(self, force: bool = False) -> None:
        """Delete vectors past their 24-hour TTL (throttled to every 5 minutes)."""
        now = time.time()
        if not force and (now - self._last_cleanup_at) < 300:
            return
        self._last_cleanup_at = now
        try:
            if not self.collection_exists():
                return
            self.client.delete(
                collection_name=COLLECTION_NAME,
                points_selector=Filter(
                    must=[FieldCondition(key="expires_at", range=Range(lt=now))]
                ),
            )
        except Exception:
            pass

    # ------------------------------------------------------------------
    # Insert
    # ------------------------------------------------------------------

    def insert_document(
        self,
        embeddings: List[list],
        chunks: List[str | dict],
        filename: str,
        doc_id: Optional[str] = None,
        session_id: Optional[str] = None,
        full_text: Optional[str] = None,
    ):
        """
        Inserts chunks for a single uploaded document identified by doc_id.
        Accepts either plain chunk strings or structured parent-child chunk dicts.
        Stores full_text on chunk 0 and expires_at on every point so state
        persists across server restarts and expires after DOC_TTL_SECONDS.
        """
        effective_doc_id = doc_id or str(uuid4())
        uploaded_at = time.time()
        expires_at = uploaded_at + DOC_TTL_SECONDS
        points = []
        for idx, (vector, chunk_item) in enumerate(zip(embeddings, chunks)):
            if isinstance(chunk_item, dict):
                chunk_text_val = chunk_item["text"]
                payload = {
                    "text": chunk_text_val,
                    "source": filename,
                    "chunk_index": idx,
                    "document": filename,
                    "doc_id": effective_doc_id,
                    "uploaded_at": uploaded_at,
                    "expires_at": expires_at,
                    "parent_id": chunk_item.get("parent_id"),
                    "parent_text": chunk_item.get("parent_text"),
                    "section": chunk_item.get("section"),
                    "role_header": chunk_item.get("role_header"),
                    "raw_text": chunk_item.get("raw_text"),
                }
            else:
                payload = {
                    "text": chunk_item,
                    "source": filename,
                    "chunk_index": idx,
                    "document": filename,
                    "doc_id": effective_doc_id,
                    "uploaded_at": uploaded_at,
                    "expires_at": expires_at,
                }
            if idx == 0 and full_text is not None:
                payload["full_text"] = full_text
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
        print(f"Inserted {len(points)} vectors (doc_id={effective_doc_id}).")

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

    def delete_by_doc_id(self, doc_id: str) -> None:
        """Removes all chunks belonging to a specific doc_id."""
        if not self.collection_exists():
            return
        self.client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=Filter(
                must=[FieldCondition(key="doc_id", match=MatchValue(value=doc_id))]
            ),
        )
        print(f"Deleted vectors (doc_id={doc_id}).")

    def delete_session(self, session_id: str):
        """Removes all chunks belonging to a specific session/user."""
        self.client.delete(
            collection_name=COLLECTION_NAME,
            points_selector=Filter(
                must=[FieldCondition(key="session_id", match=MatchValue(value=session_id))]
            ),
        )

    # ------------------------------------------------------------------
    # Persistent metadata & document text reconstruction
    # ------------------------------------------------------------------

    def _scroll_doc_points(
        self,
        doc_id: Optional[str] = None,
        filename: Optional[str] = None,
    ) -> list:
        if not doc_id and not filename:
            return []
        try:
            if not self.collection_exists():
                return []
        except Exception:
            return []

        condition = (
            FieldCondition(key="doc_id", match=MatchValue(value=doc_id))
            if doc_id
            else FieldCondition(key="document", match=MatchValue(value=filename))
        )

        records = []
        offset = None
        while True:
            batch, next_offset = self.client.scroll(
                collection_name=COLLECTION_NAME,
                scroll_filter=Filter(must=[condition]),
                limit=500,
                offset=offset,
                with_payload=True,
                with_vectors=False,
            )
            records.extend(batch)
            if next_offset is None:
                break
            offset = next_offset
        return records

    def get_document_metadata(self, doc_id: str) -> Optional[dict]:
        """Return non-expired metadata for a doc_id from Qdrant, or None."""
        records = self._scroll_doc_points(doc_id=doc_id)
        if not records:
            return None

        now = time.time()
        first_payload = records[0].payload or {}
        expires_at = first_payload.get("expires_at")
        if expires_at is not None and float(expires_at) <= now:
            self.delete_by_doc_id(doc_id)
            return None

        return {
            "doc_id": doc_id,
            "filename": first_payload.get("document") or first_payload.get("source") or "resume.pdf",
            "chunks": len(records),
            "expires_at": expires_at,
        }

    def get_document_text(
        self,
        doc_id: Optional[str] = None,
        filename: Optional[str] = None,
    ) -> Optional[str]:
        """Reconstruct full resume text from Qdrant payloads, respecting TTL."""
        records = self._scroll_doc_points(doc_id=doc_id, filename=filename)
        if not records:
            return None

        now = time.time()
        valid_payloads = []
        for rec in records:
            payload = rec.payload or {}
            expires_at = payload.get("expires_at")
            if expires_at is not None and float(expires_at) <= now:
                if doc_id:
                    self.delete_by_doc_id(doc_id)
                return None
            valid_payloads.append(payload)

        if not valid_payloads:
            return None

        for payload in valid_payloads:
            full_text = payload.get("full_text")
            if isinstance(full_text, str) and full_text.strip():
                return full_text

        valid_payloads.sort(key=lambda p: p.get("chunk_index", 0))
        joined = "\n".join(p.get("text", "") for p in valid_payloads if p.get("text"))
        return joined or None

    def get_document_chunks(
        self,
        doc_id: Optional[str] = None,
        filename: Optional[str] = None,
    ) -> list[dict]:
        """Return all non-expired chunk records for a document, ordered by chunk_index."""
        records = self._scroll_doc_points(doc_id=doc_id, filename=filename)
        if not records:
            return []

        now = time.time()
        chunks: list[dict] = []
        for rec in records:
            payload = rec.payload or {}
            expires_at = payload.get("expires_at")
            if expires_at is not None and float(expires_at) <= now:
                if doc_id:
                    self.delete_by_doc_id(doc_id)
                return []
            chunks.append(
                {
                    "text": payload.get("text", ""),
                    "raw_text": payload.get("raw_text") or payload.get("text", ""),
                    "parent_id": payload.get("parent_id"),
                    "parent_text": payload.get("parent_text"),
                    "section": payload.get("section"),
                    "role_header": payload.get("role_header"),
                    "source": payload.get("source") or payload.get("document") or "resume.pdf",
                    "doc_id": payload.get("doc_id") or doc_id,
                    "chunk_index": payload.get("chunk_index", 0),
                }
            )

        chunks.sort(key=lambda c: c.get("chunk_index", 0))
        return chunks

    # ------------------------------------------------------------------
    # Latest document resolution (dev fallback only) & Search (scoped)
    # ------------------------------------------------------------------

    def _get_latest_field(self, field_name: str) -> Optional[str]:
        """Scrolls payloads to find the non-expired field value with the highest uploaded_at."""
        if not self.collection_exists():
            return None

        now = time.time()
        latest_value: Optional[str] = None
        latest_ts: float = -1.0
        offset = None

        while True:
            records, next_offset = self.client.scroll(
                collection_name=COLLECTION_NAME,
                scroll_filter=None,
                limit=500,
                offset=offset,
                with_payload=[field_name, "uploaded_at", "expires_at"],
                with_vectors=False,
            )
            for record in records:
                payload = record.payload or {}
                expires_at = payload.get("expires_at")
                if expires_at is not None and float(expires_at) <= now:
                    continue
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
        self.cleanup_expired_documents()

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

        results = self.client.search(
            collection_name=COLLECTION_NAME,
            query_vector=query_vector,
            query_filter=query_filter,
            limit=limit,
            with_payload=True,
            score_threshold=score_threshold,
        )

        now = time.time()
        return [
            r for r in results
            if not (
                (r.payload or {}).get("expires_at") is not None
                and float((r.payload or {})["expires_at"]) <= now
            )
        ]


qdrant_service = QdrantService()
