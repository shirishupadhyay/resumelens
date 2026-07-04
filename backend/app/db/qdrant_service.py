from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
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

    def create_collection(self, vector_size: int):

        collections = self.client.get_collections()

        names = [c.name for c in collections.collections]

        if COLLECTION_NAME in names:
            print("Collection already exists.")
            return

        self.client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE
            )
        )

        print("Collection created.")

    def insert_document(
        self,
        embeddings,
        chunks,
        filename
    ):

        points = []

        for idx, (vector, chunk) in enumerate(zip(embeddings, chunks)):

            points.append(
                PointStruct(
                    id=str(uuid4()),
                    vector=vector,
                    payload={
                        "text": chunk,
                        "source": filename,
                        "chunk_index": idx,
                        "document": filename
                    }
                )
            )

        self.client.upsert(
            collection_name=COLLECTION_NAME,
            points=points
        )

        print("Vectors inserted.")

    def search(
        self,
        query_vector,
        limit: int = 5
    ):

        results = self.client.search(
            collection_name=COLLECTION_NAME,
            query_vector=query_vector,
            limit=limit,
            with_payload=True
        )

        return results


qdrant_service = QdrantService()
