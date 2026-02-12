"""RAPTOR hierarchical summarization for multi-level retrieval."""

import numpy as np
from typing import Any
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score

from app.utils.openrouter_client import OpenRouterClient
from app.config import get_settings

settings = get_settings()


SUMMARIZATION_PROMPT = """You are summarizing a collection of related text passages from a book.
Create a coherent summary that captures the key ideas, arguments, and concepts.

Text passages to summarize:
{texts}

Write a clear, comprehensive summary that:
1. Captures the main ideas and arguments
2. Preserves important details and examples
3. Maintains the logical flow and connections between ideas
4. Is self-contained and understandable without the original text

Summary:"""


class RaptorSummarizer:
    """
    Implements RAPTOR (Recursive Abstractive Processing for Tree-Organized Retrieval).
    Creates hierarchical summaries at multiple abstraction levels.
    """

    def __init__(self, client: OpenRouterClient | None = None):
        self.client = client or OpenRouterClient()

    async def create_level_summaries(
        self,
        chunks: list[Any],
        level: int,
        min_clusters: int = 3,
        max_clusters: int = 20
    ) -> list[dict]:
        """
        Create summaries for a given RAPTOR level.

        Args:
            chunks: List of BookChunk objects from the previous level
            level: The RAPTOR level being created (1, 2, or 3)
            min_clusters: Minimum number of clusters
            max_clusters: Maximum number of clusters

        Returns:
            List of summary dicts with content and metadata
        """
        if len(chunks) < min_clusters:
            return []

        # Extract embeddings and contents
        embeddings = np.array([chunk.embedding for chunk in chunks])
        contents = [chunk.content for chunk in chunks]

        # Determine optimal number of clusters
        n_clusters = self._find_optimal_clusters(
            embeddings,
            min_clusters,
            min(max_clusters, len(chunks) - 1)
        )

        # Cluster the chunks
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        cluster_labels = kmeans.fit_predict(embeddings)

        # Group chunks by cluster
        clusters = {}
        for i, label in enumerate(cluster_labels):
            if label not in clusters:
                clusters[label] = []
            clusters[label].append(chunks[i])

        # Create summaries for each cluster
        summaries = []
        print(f"[RAPTOR] Creating {len(clusters)} summaries for level {level}...")
        for cluster_id, cluster_chunks in clusters.items():
            # Combine texts from cluster
            combined_text = "\n\n---\n\n".join([c.content for c in cluster_chunks])
            print(f"[RAPTOR] Level {level}, cluster {cluster_id}: {len(cluster_chunks)} chunks, {len(combined_text)} chars")

            # Generate summary
            print(f"[RAPTOR] Level {level}, cluster {cluster_id}: Generating summary...")
            summary_content = await self._generate_summary(combined_text)
            print(f"[RAPTOR] Level {level}, cluster {cluster_id}: Summary generated ({len(summary_content)} chars)")

            # Use the most common chapter title in the cluster
            chapter_titles = [c.chapter_title for c in cluster_chunks if c.chapter_title]
            chapter_title = max(set(chapter_titles), key=chapter_titles.count) if chapter_titles else None

            summaries.append({
                "content": summary_content,
                "chapter_title": chapter_title,
                "parent_chunk_id": cluster_chunks[0].id,  # Reference first chunk as parent
                "source_chunk_ids": [c.id for c in cluster_chunks]
            })

        return summaries

    def _find_optimal_clusters(
        self,
        embeddings: np.ndarray,
        min_k: int,
        max_k: int
    ) -> int:
        """Find optimal number of clusters using silhouette score."""
        if len(embeddings) <= min_k:
            return min_k

        best_k = min_k
        best_score = -1

        for k in range(min_k, min(max_k + 1, len(embeddings))):
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            labels = kmeans.fit_predict(embeddings)

            if len(set(labels)) < 2:
                continue

            score = silhouette_score(embeddings, labels)
            if score > best_score:
                best_score = score
                best_k = k

        return best_k

    async def _generate_summary(self, text: str) -> str:
        """Generate a summary of the given text."""
        # Truncate if too long (rough token estimate)
        max_chars = 15000  # ~3750 tokens
        if len(text) > max_chars:
            text = text[:max_chars] + "..."

        prompt = SUMMARIZATION_PROMPT.format(texts=text)
        print(f"[RAPTOR] _generate_summary: Calling LLM with {len(prompt)} chars prompt...")

        response = await self.client.complete(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=1500
        )
        print(f"[RAPTOR] _generate_summary: LLM responded with {len(response)} chars")

        return response.strip()
