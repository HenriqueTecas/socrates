"""BookChunk model for storing text chunks with embeddings."""

import uuid
from datetime import datetime
from sqlalchemy import String, Integer, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from pgvector.sqlalchemy import Vector

from app.database import Base


class BookChunk(Base):
    """Represents a chunk of text from a book with vector embedding."""

    __tablename__ = "book_chunks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    book_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("books.id", ondelete="CASCADE"),
        nullable=False
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    chapter_title: Mapped[str | None] = mapped_column(String(500))
    page_number: Mapped[int | None] = mapped_column(Integer)
    chunk_index: Mapped[int] = mapped_column(Integer, nullable=False)
    raptor_level: Mapped[int] = mapped_column(
        Integer,
        default=0
    )  # 0=original, 1-3=summary levels
    parent_chunk_id: Mapped[uuid.UUID | None] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("book_chunks.id"),
        nullable=True
    )
    embedding = mapped_column(Vector(384))  # all-MiniLM-L6-v2 dimension
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    # Relationships
    book: Mapped["Book"] = relationship("Book", back_populates="chunks")
    parent_chunk: Mapped["BookChunk | None"] = relationship(
        "BookChunk",
        remote_side=[id],
        backref="child_chunks"
    )

    def __repr__(self) -> str:
        return f"<BookChunk(id={self.id}, book_id={self.book_id}, level={self.raptor_level})>"
