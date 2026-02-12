"""Service for cross-book analysis and connections."""

import uuid
from typing import Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models import Book, IntellectualFramework
from app.chains.crossbook_connector import CrossBookConnector, CrossBookSynthesizer


class CrossBookService:
    """Service for finding and utilizing connections between books."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.connector = CrossBookConnector()
        self.synthesizer = CrossBookSynthesizer()

    async def get_all_frameworks(self) -> list[dict[str, Any]]:
        """Get frameworks for all processed books."""
        result = await self.db.execute(
            select(IntellectualFramework, Book)
            .join(Book, IntellectualFramework.book_id == Book.id)
            .where(Book.processing_status == "completed")
        )

        frameworks = []
        for framework, book in result.all():
            fw_dict = framework.to_dict()
            fw_dict["title"] = book.title
            fw_dict["author"] = book.author
            fw_dict["book_id"] = str(book.id)
            frameworks.append(fw_dict)

        return frameworks

    async def find_connections(
        self,
        book_ids: list[uuid.UUID] | None = None,
        context: str | None = None
    ) -> dict[str, Any]:
        """
        Find connections between books.

        Args:
            book_ids: Specific books to compare (or all if None)
            context: Optional discussion context

        Returns:
            Dictionary of connections
        """
        if book_ids:
            # Get specific books
            frameworks = []
            for book_id in book_ids:
                result = await self.db.execute(
                    select(IntellectualFramework, Book)
                    .join(Book, IntellectualFramework.book_id == Book.id)
                    .where(Book.id == book_id)
                )
                row = result.first()
                if row:
                    framework, book = row
                    fw_dict = framework.to_dict()
                    fw_dict["title"] = book.title
                    fw_dict["author"] = book.author
                    frameworks.append(fw_dict)
        else:
            frameworks = await self.get_all_frameworks()

        if len(frameworks) < 2:
            return {
                "error": "Need at least 2 books to find connections",
                "books_available": len(frameworks)
            }

        return await self.connector.find_connections(frameworks, context)

    async def find_related_books(
        self,
        book_id: uuid.UUID,
        topic: str
    ) -> list[dict[str, Any]]:
        """
        Find books related to a specific topic from a given book.

        Args:
            book_id: The primary book
            topic: Topic to find related books for

        Returns:
            List of related books with relevance info
        """
        # Get the primary book's framework
        result = await self.db.execute(
            select(IntellectualFramework, Book)
            .join(Book, IntellectualFramework.book_id == Book.id)
            .where(Book.id == book_id)
        )
        row = result.first()
        if not row:
            return []

        primary_framework, primary_book = row

        # Get all other frameworks
        result = await self.db.execute(
            select(IntellectualFramework, Book)
            .join(Book, IntellectualFramework.book_id == Book.id)
            .where(
                Book.id != book_id,
                Book.processing_status == "completed"
            )
        )

        related = []
        for framework, book in result.all():
            # Calculate relevance (simplified - could use embeddings)
            relevance = self._calculate_relevance(
                primary_framework.to_dict(),
                framework.to_dict(),
                topic
            )

            if relevance > 0.3:  # Threshold
                related.append({
                    "book_id": str(book.id),
                    "title": book.title,
                    "author": book.author,
                    "relevance_score": relevance,
                    "connection_type": self._get_connection_type(
                        primary_framework.to_dict(),
                        framework.to_dict()
                    )
                })

        # Sort by relevance
        related.sort(key=lambda x: x["relevance_score"], reverse=True)

        return related

    def _calculate_relevance(
        self,
        primary: dict,
        other: dict,
        topic: str
    ) -> float:
        """
        Calculate relevance between two frameworks for a topic.
        Simplified version - could be enhanced with embeddings.
        """
        topic_lower = topic.lower()
        score = 0.0

        # Check thesis overlap
        primary_thesis = str(primary.get("central_thesis", {})).lower()
        other_thesis = str(other.get("central_thesis", {})).lower()

        if topic_lower in primary_thesis and topic_lower in other_thesis:
            score += 0.3

        # Check argument overlap
        primary_args = str(primary.get("key_arguments", [])).lower()
        other_args = str(other.get("key_arguments", [])).lower()

        if topic_lower in primary_args and topic_lower in other_args:
            score += 0.2

        # Check philosophical positions
        primary_phil = str(primary.get("philosophical_positions", {})).lower()
        other_phil = str(other.get("philosophical_positions", {})).lower()

        # Simple word overlap
        primary_words = set(primary_phil.split())
        other_words = set(other_phil.split())
        overlap = len(primary_words & other_words)

        if overlap > 5:
            score += 0.2

        # Check intellectual lineage
        primary_lineage = str(primary.get("intellectual_lineage", {})).lower()
        other_lineage = str(other.get("intellectual_lineage", {})).lower()

        if any(word in other_lineage for word in primary_lineage.split() if len(word) > 5):
            score += 0.3

        return min(score, 1.0)

    def _get_connection_type(self, primary: dict, other: dict) -> str:
        """Determine the type of connection between books."""
        # Check if same tradition
        primary_tradition = (
            primary.get("intellectual_lineage", {}) or {}
        ).get("tradition", "")
        other_tradition = (
            other.get("intellectual_lineage", {}) or {}
        ).get("tradition", "")

        if primary_tradition and other_tradition:
            if primary_tradition.lower() == other_tradition.lower():
                return "same_tradition"

        # Check for direct influence
        primary_influences = str(
            (primary.get("intellectual_lineage", {}) or {}).get("influences", [])
        ).lower()
        other_title = str(other.get("title", "")).lower()

        if other_title in primary_influences:
            return "influenced_by"

        # Check for opposing positions
        primary_positions = primary.get("philosophical_positions", {}) or {}
        other_positions = other.get("philosophical_positions", {}) or {}

        for key in primary_positions:
            if key in other_positions:
                if primary_positions[key] and other_positions[key]:
                    # Very simplified opposition detection
                    if "not" in primary_positions[key] or "not" in other_positions[key]:
                        return "opposing_views"

        return "thematic_overlap"

    async def generate_synthesis(
        self,
        book_ids: list[uuid.UUID],
        topic: str,
        conversation_history: list[dict[str, str]],
        user_message: str
    ) -> str:
        """
        Generate a response that synthesizes insights from multiple books.

        Args:
            book_ids: Books to synthesize
            topic: Current discussion topic
            conversation_history: Previous messages
            user_message: Current user message

        Returns:
            Synthesized response
        """
        # Get frameworks
        frameworks = []
        for book_id in book_ids:
            result = await self.db.execute(
                select(IntellectualFramework, Book)
                .join(Book, IntellectualFramework.book_id == Book.id)
                .where(Book.id == book_id)
            )
            row = result.first()
            if row:
                framework, book = row
                fw_dict = framework.to_dict()
                fw_dict["title"] = book.title
                fw_dict["author"] = book.author
                frameworks.append(fw_dict)

        if len(frameworks) < 2:
            raise ValueError("Need at least 2 books for synthesis")

        # Find connections
        connections = await self.connector.find_connections(frameworks, topic)

        # Generate synthesis
        return await self.synthesizer.synthesize_response(
            topic=topic,
            frameworks=frameworks,
            connections=connections,
            history=conversation_history,
            user_input=user_message
        )
