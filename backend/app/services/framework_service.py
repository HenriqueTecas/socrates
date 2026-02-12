"""Service for extracting and managing intellectual frameworks."""

import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import Book, BookChunk, IntellectualFramework
from app.chains.framework_extractor import FrameworkExtractor


class FrameworkService:
    """Service for framework extraction and retrieval."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.extractor = FrameworkExtractor()

    async def extract_framework(self, book_id: uuid.UUID) -> IntellectualFramework:
        """
        Extract intellectual framework from a processed book.

        Args:
            book_id: UUID of the book

        Returns:
            The created IntellectualFramework object
        """
        # Get book
        result = await self.db.execute(
            select(Book).where(Book.id == book_id)
        )
        book = result.scalar_one_or_none()
        if not book:
            raise ValueError(f"Book {book_id} not found")

        # Get all chunks for the book
        result = await self.db.execute(
            select(BookChunk)
            .where(BookChunk.book_id == book_id)
            .order_by(BookChunk.raptor_level.desc(), BookChunk.chunk_index)
        )
        chunks = list(result.scalars().all())

        if not chunks:
            raise ValueError(f"No chunks found for book {book_id}")

        # Extract framework
        framework_data = await self.extractor.extract_from_chunks(
            title=book.title,
            author=book.author,
            chunks=chunks
        )

        # Create framework record
        framework = IntellectualFramework(
            book_id=book_id,
            central_thesis=framework_data.get("central_thesis", {}),
            key_arguments=framework_data.get("key_arguments", []),
            heuristics=framework_data.get("heuristics"),
            philosophical_positions=framework_data.get("philosophical_positions"),
            worldview_assumptions=framework_data.get("worldview_assumptions"),
            unique_contributions=framework_data.get("unique_contributions"),
            tensions_contradictions=framework_data.get("tensions_contradictions"),
            intellectual_lineage=framework_data.get("intellectual_lineage"),
            strongest_counterarguments=framework_data.get("strongest_counterarguments"),
            key_vocabulary=framework_data.get("key_vocabulary")
        )

        self.db.add(framework)
        await self.db.commit()

        return framework

    async def get_framework(self, book_id: uuid.UUID) -> IntellectualFramework | None:
        """Get the framework for a book."""
        result = await self.db.execute(
            select(IntellectualFramework)
            .where(IntellectualFramework.book_id == book_id)
        )
        return result.scalar_one_or_none()

    async def get_framework_summary(self, book_id: uuid.UUID) -> dict | None:
        """Get a condensed version of the framework for prompt injection."""
        framework = await self.get_framework(book_id)
        if not framework:
            return None

        # Create a condensed version for the chat context
        return {
            "central_thesis": framework.central_thesis.get("statement") if framework.central_thesis else None,
            "key_arguments": [
                {
                    "claim": arg.get("claim"),
                    "strength": arg.get("strength")
                }
                for arg in (framework.key_arguments or [])[:5]  # Top 5 arguments
            ],
            "worldview_assumptions": [
                a.get("assumption")
                for a in (framework.worldview_assumptions or [])[:3]
            ],
            "tensions": [
                t.get("tension")
                for t in (framework.tensions_contradictions or [])[:3]
            ],
            "unique_contributions": (framework.unique_contributions or [])[:3]
        }
