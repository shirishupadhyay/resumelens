from sentence_transformers import SentenceTransformer

from app.core.config import EMBEDDING_MODEL


class EmbeddingService:

    def __init__(self):

        print(f"Loading embedding model: {EMBEDDING_MODEL}")

        self.model = SentenceTransformer(
            EMBEDDING_MODEL
        )

    def embed_chunks(self, chunks: list[str]):

        """
        Convert chunks into embeddings.
        """

        embeddings = self.model.encode(
            chunks,
            show_progress_bar=True,
            convert_to_numpy=True
        )

        return embeddings.tolist()

    def embedding_dimension(self):

        return self.model.get_sentence_embedding_dimension()


embedding_service = EmbeddingService()
