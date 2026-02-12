"""Service for retrieving relevant chunks using vector similarity."""

import uuid
from typing import Any
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text

from app.models import BookChunk
from app.utils.embeddings import EmbeddingService


class RetrievalService:
    """Service for semantic retrieval of book chunks."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.embedding_service = EmbeddingService()

    async def retrieve(
        self,
        book_id: uuid.UUID,
        query: str,
        top_k: int = 5,
        include_raptor_levels: bool = True
    ) -> list[dict[str, Any]]:
        """
        Retrieve the most relevant chunks for a query.

        Args:
            book_id: UUID of the book to search
            query: The search query
            top_k: Number of results to return
            include_raptor_levels: Whether to include RAPTOR summary chunks

        Returns:
            List of chunk dictionaries with relevance scores
        """
        # Generate query embedding
        query_embedding = await self.embedding_service.embed_text(query)

        # Build the query
        # Using pgvector's cosine distance operator
        embedding_str = f"[{','.join(map(str, query_embedding))}]"

        # Embed vector string directly in SQL (pgvector needs literal)
        if include_raptor_levels:
            # Retrieve from all RAPTOR levels
            query_sql = text(f"""
                SELECT
                    id,
                    content,
                    chapter_title,
                    page_number,
                    chunk_index,
                    raptor_level,
                    1 - (embedding <=> '{embedding_str}'::vector) as relevance_score
                FROM book_chunks
                WHERE book_id = :book_id
                ORDER BY embedding <=> '{embedding_str}'::vector
                LIMIT :top_k
            """)
        else:
            # Only retrieve original chunks (level 0)
            query_sql = text(f"""
                SELECT
                    id,
                    content,
                    chapter_title,
                    page_number,
                    chunk_index,
                    raptor_level,
                    1 - (embedding <=> '{embedding_str}'::vector) as relevance_score
                FROM book_chunks
                WHERE book_id = :book_id AND raptor_level = 0
                ORDER BY embedding <=> '{embedding_str}'::vector
                LIMIT :top_k
            """)

        result = await self.db.execute(
            query_sql,
            {
                "book_id": str(book_id),
                "top_k": top_k
            }
        )

        rows = result.fetchall()

        return [
            {
                "chunk_id": row.id,
                "content": row.content,
                "chapter_title": row.chapter_title,
                "page_number": row.page_number,
                "chunk_index": row.chunk_index,
                "raptor_level": row.raptor_level,
                "relevance_score": float(row.relevance_score)
            }
            for row in rows
        ]

    async def retrieve_multi_level(
        self,
        book_id: uuid.UUID,
        query: str,
        chunks_per_level: int = 2
    ) -> list[dict[str, Any]]:
        """
        Retrieve chunks from multiple RAPTOR levels.
        This provides both detailed passages and higher-level summaries.

        Args:
            book_id: UUID of the book
            query: The search query
            chunks_per_level: Number of chunks to retrieve per level

        Returns:
            List of chunks from different levels
        """
        query_embedding = await self.embedding_service.embed_text(query)
        embedding_str = f"[{','.join(map(str, query_embedding))}]"

        # Get the distinct raptor levels for this book
        levels_result = await self.db.execute(
            select(BookChunk.raptor_level)
            .where(BookChunk.book_id == book_id)
            .distinct()
        )
        levels = [row[0] for row in levels_result.fetchall()]

        all_chunks = []

        for level in levels:
            query_sql = text(f"""
                SELECT
                    id,
                    content,
                    chapter_title,
                    page_number,
                    chunk_index,
                    raptor_level,
                    1 - (embedding <=> '{embedding_str}'::vector) as relevance_score
                FROM book_chunks
                WHERE book_id = :book_id AND raptor_level = :level
                ORDER BY embedding <=> '{embedding_str}'::vector
                LIMIT :limit
            """)

            result = await self.db.execute(
                query_sql,
                {
                    "book_id": str(book_id),
                    "level": level,
                    "limit": chunks_per_level
                }
            )

            rows = result.fetchall()

            for row in rows:
                all_chunks.append({
                    "chunk_id": row.id,
                    "content": row.content,
                    "chapter_title": row.chapter_title,
                    "page_number": row.page_number,
                    "chunk_index": row.chunk_index,
                    "raptor_level": row.raptor_level,
                    "relevance_score": float(row.relevance_score)
                })

        # Sort by relevance score
        all_chunks.sort(key=lambda x: x["relevance_score"], reverse=True)

        return all_chunks

    async def retrieve_by_chapter(
        self,
        book_id: uuid.UUID,
        chapter_title: str,
        top_k: int = 5
    ) -> list[dict[str, Any]]:
        """Retrieve chunks from a specific chapter."""
        result = await self.db.execute(
            select(BookChunk)
            .where(
                BookChunk.book_id == book_id,
                BookChunk.chapter_title == chapter_title,
                BookChunk.raptor_level == 0
            )
            .order_by(BookChunk.chunk_index)
            .limit(top_k)
        )

        chunks = result.scalars().all()

        return [
            {
                "chunk_id": chunk.id,
                "content": chunk.content,
                "chapter_title": chunk.chapter_title,
                "page_number": chunk.page_number,
                "chunk_index": chunk.chunk_index,
                "raptor_level": chunk.raptor_level,
                "relevance_score": 1.0  # Chapter match, not semantic
            }
            for chunk in chunks
        ]
