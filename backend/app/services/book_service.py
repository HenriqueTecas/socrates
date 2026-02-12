"""Service for managing books."""

import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete

from app.models import Book


class BookService:
    """Service for book CRUD operations."""

    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_book(
        self,
        title: str,
        file_path: str,
        file_type: str,
        author: str | None = None,
        total_pages: int | None = None
    ) -> Book:
        """Create a new book record."""
        book = Book(
            title=title,
            author=author,
            file_path=file_path,
            file_type=file_type,
            total_pages=total_pages,
            processing_status="pending"
        )
        self.db.add(book)
        await self.db.flush()
        return book

    async def get_book(self, book_id: uuid.UUID) -> Book | None:
        """Get a book by ID."""
        result = await self.db.execute(
            select(Book).where(Book.id == book_id)
        )
        return result.scalar_one_or_none()

    async def list_books(self) -> list[Book]:
        """List all books ordered by creation date."""
        result = await self.db.execute(
            select(Book).order_by(Book.created_at.desc())
        )
        return list(result.scalars().all())

    async def update_status(self, book_id: uuid.UUID, status: str) -> None:
        """Update the processing status of a book."""
        book = await self.get_book(book_id)
        if book:
            book.processing_status = status
            await self.db.flush()

    async def update_total_pages(self, book_id: uuid.UUID, total_pages: int) -> None:
        """Update the total pages of a book."""
        book = await self.get_book(book_id)
        if book:
            book.total_pages = total_pages
            await self.db.flush()

    async def delete_book(self, book_id: uuid.UUID) -> None:
        """Delete a book and all associated data."""
        await self.db.execute(
            delete(Book).where(Book.id == book_id)
        )
        await self.db.flush()
