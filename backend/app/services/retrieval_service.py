from app.services.embedding_service import embedding_service
from app.db.qdrant_service import qdrant_service


class RetrievalService:

    def retrieve(
        self,
        question: str,
        top_k: int = 5
    ):

        print("\nGenerating query embedding...")

        query_embedding = embedding_service.embed_chunks(
            [question]
        )[0]

        print("Searching Qdrant...")

        results = qdrant_service.search(
            query_embedding,
            limit=top_k
        )

        output = []

        for result in results:

            output.append(
                {
                    "score": round(result.score, 4),
                    "text": result.payload["text"],
                    "source": result.payload["source"]
                }
            )

        return output


retrieval_service = RetrievalService()
