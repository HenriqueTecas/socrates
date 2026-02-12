"""Books API endpoints."""

import uuid
from pathlib import Path
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.config import get_settings
from app.models import Book, IntellectualFramework
from app.schemas.book import BookCreate, BookResponse, BookListResponse, ProcessingStatus
from app.schemas.framework import FrameworkResponse
from app.services.book_service import BookService
from app.services.ingestion_service import IngestionService

router = APIRouter()
settings = get_settings()


@router.post("/upload", response_model=BookResponse)
async def upload_book(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str | None = None,
    author: str | None = None,
    db: AsyncSession = Depends(get_db)
):
    """Upload a PDF or EPUB file for processing."""
    # Validate file type
    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in [".pdf", ".epub"]:
        raise HTTPException(
            status_code=400,
            detail="Only PDF and EPUB files are supported"
        )

    # Save file
    file_id = uuid.uuid4()
    file_path = settings.upload_dir / f"{file_id}{file_ext}"

    content = await file.read()
    with open(file_path, "wb") as f:
        f.write(content)

    # Create book record
    book_service = BookService(db)
    book = await book_service.create_book(
        title=title or Path(file.filename).stem,
        author=author,
        file_path=str(file_path),
        file_type=file_ext[1:]  # Remove the dot
    )

    # Start background processing
    background_tasks.add_task(
        IngestionService.process_book_background,
        str(book.id),
        str(settings.database_url)
    )

    return BookResponse.model_validate(book)


@router.get("", response_model=list[BookListResponse])
async def list_books(
    db: AsyncSession = Depends(get_db)
):
    """List all uploaded books."""
    book_service = BookService(db)
    books = await book_service.list_books()
    return [BookListResponse.model_validate(book) for book in books]


@router.get("/{book_id}", response_model=BookResponse)
async def get_book(
    book_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get book details by ID."""
    book_service = BookService(db)
    book = await book_service.get_book(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return BookResponse.model_validate(book)


@router.get("/{book_id}/status", response_model=ProcessingStatus)
async def get_processing_status(
    book_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get processing status of a book."""
    book_service = BookService(db)
    book = await book_service.get_book(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    return ProcessingStatus(
        book_id=book.id,
        status=book.processing_status
    )


@router.get("/{book_id}/framework", response_model=FrameworkResponse)
async def get_framework(
    book_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get extracted intellectual framework for a book."""
    result = await db.execute(
        select(IntellectualFramework)
        .where(IntellectualFramework.book_id == book_id)
    )
    framework = result.scalar_one_or_none()

    if not framework:
        raise HTTPException(
            status_code=404,
            detail="Framework not found. Book may still be processing."
        )

    return FrameworkResponse.model_validate(framework)


@router.delete("/{book_id}")
async def delete_book(
    book_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Delete a book and all associated data."""
    book_service = BookService(db)
    book = await book_service.get_book(book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    # Delete the file
    file_path = Path(book.file_path)
    if file_path.exists():
        file_path.unlink()

    await book_service.delete_book(book_id)
    return {"message": "Book deleted successfully"}
