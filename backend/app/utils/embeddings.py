"""Embedding service using local sentence-transformers model."""

from typing import Sequence
from functools import lru_cache

from sentence_transformers import SentenceTransformer


# Use a cached model instance to avoid reloading
@lru_cache(maxsize=1)
def get_embedding_model(model_name: str = "all-MiniLM-L6-v2") -> SentenceTransformer:
    """Get cached embedding model instance."""
    return SentenceTransformer(model_name)


class EmbeddingService:
    """Service for generating text embeddings using local sentence-transformers.

    Uses all-MiniLM-L6-v2 by default which:
    - Is free and runs locally (no API key needed)
    - Has 384 dimensions (smaller than OpenAI's 1536)
    - Is fast and provides good quality embeddings
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        self.model_name = model_name
        self.model = get_embedding_model(model_name)
        self.dimension = self.model.get_sentence_embedding_dimension()

    def embed_text(self, text: str) -> list[float]:
        """Generate embedding for a single text."""
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        """Generate embeddings for multiple texts."""
        if not texts:
            return []

        # Clean texts - remove empty strings
        cleaned_texts = [t.strip() for t in texts if t.strip()]

        if not cleaned_texts:
            return []

        embeddings = self.model.encode(cleaned_texts, convert_to_numpy=True)
        return embeddings.tolist()

    def embed_texts_batch(
        self,
        texts: Sequence[str],
        batch_size: int = 64
    ) -> list[list[float]]:
        """
        Generate embeddings for texts in batches.
        For local model, we can process larger batches efficiently.
        """
        if not texts:
            return []

        # Clean texts
        cleaned_texts = [t.strip() for t in texts if t.strip()]

        if not cleaned_texts:
            return []

        # sentence-transformers handles batching internally
        embeddings = self.model.encode(
            cleaned_texts,
            convert_to_numpy=True,
            batch_size=batch_size,
            show_progress_bar=False
        )
        return embeddings.tolist()

    # Async wrappers for compatibility with existing code
    async def embed_text(self, text: str) -> list[float]:
        """Async wrapper for embed_text."""
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding.tolist()

    async def embed_texts(self, texts: Sequence[str]) -> list[list[float]]:
        """Async wrapper for embed_texts."""
        if not texts:
            return []

        cleaned_texts = [t.strip() for t in texts if t.strip()]

        if not cleaned_texts:
            return []

        embeddings = self.model.encode(cleaned_texts, convert_to_numpy=True)
        return embeddings.tolist()

    async def embed_texts_batch(
        self,
        texts: Sequence[str],
        batch_size: int = 64
    ) -> list[list[float]]:
        """Async wrapper for embed_texts_batch."""
        if not texts:
            return []

        cleaned_texts = [t.strip() for t in texts if t.strip()]

        if not cleaned_texts:
            return []

        embeddings = self.model.encode(
            cleaned_texts,
            convert_to_numpy=True,
            batch_size=batch_size,
            show_progress_bar=False
        )
        return embeddings.tolist()
