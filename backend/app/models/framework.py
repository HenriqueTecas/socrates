"""IntellectualFramework model for storing extracted book frameworks."""

import uuid
from datetime import datetime
from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from app.database import Base


class IntellectualFramework(Base):
    """Represents the extracted intellectual framework of a book."""

    __tablename__ = "intellectual_frameworks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4
    )
    book_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("books.id", ondelete="CASCADE"),
        unique=True,
        nullable=False
    )

    # Core thesis and arguments
    central_thesis: Mapped[dict] = mapped_column(JSONB, nullable=False)
    key_arguments: Mapped[list] = mapped_column(JSONB, nullable=False)

    # Mental models and philosophical positions
    heuristics: Mapped[list | None] = mapped_column(JSONB)
    philosophical_positions: Mapped[dict | None] = mapped_column(JSONB)

    # Worldview and assumptions
    worldview_assumptions: Mapped[list | None] = mapped_column(JSONB)

    # Unique contributions and tensions
    unique_contributions: Mapped[list | None] = mapped_column(JSONB)
    tensions_contradictions: Mapped[list | None] = mapped_column(JSONB)

    # Context and vocabulary
    intellectual_lineage: Mapped[dict | None] = mapped_column(JSONB)
    strongest_counterarguments: Mapped[list | None] = mapped_column(JSONB)
    key_vocabulary: Mapped[list | None] = mapped_column(JSONB)

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.utcnow
    )

    # Relationships
    book: Mapped["Book"] = relationship("Book", back_populates="framework")

    def __repr__(self) -> str:
        return f"<IntellectualFramework(id={self.id}, book_id={self.book_id})>"

    def to_dict(self) -> dict:
        """Convert framework to dictionary for prompt injection."""
        return {
            "central_thesis": self.central_thesis,
            "key_arguments": self.key_arguments,
            "heuristics": self.heuristics,
            "philosophical_positions": self.philosophical_positions,
            "worldview_assumptions": self.worldview_assumptions,
            "unique_contributions": self.unique_contributions,
            "tensions_contradictions": self.tensions_contradictions,
            "intellectual_lineage": self.intellectual_lineage,
            "key_vocabulary": self.key_vocabulary
        }
