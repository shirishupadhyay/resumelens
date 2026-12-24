import threading

from app.core.config import EMBEDDING_MODEL


class EmbeddingService:

    def __init__(self):
        self._model = None
        self._lock = threading.Lock()

    def _get_model(self):
        if self._model is None:
            with self._lock:
                if self._model is None:
                    from sentence_transformers import SentenceTransformer

                    print(f"Loading embedding model: {EMBEDDING_MODEL}")
                    self._model = SentenceTransformer(EMBEDDING_MODEL)
        return self._model

    def embed_chunks(self, chunks: list[str]):
        """Convert chunks into embeddings."""
        model = self._get_model()
        embeddings = model.encode(
            chunks,
            show_progress_bar=False,
            convert_to_numpy=True,
        )
        return embeddings.tolist()

    def embedding_dimension(self):
        return self._get_model().get_sentence_embedding_dimension()


embedding_service = EmbeddingService()
