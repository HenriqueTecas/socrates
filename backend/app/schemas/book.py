"""Pydantic schemas for books."""

import uuid
from datetime import datetime
from pydantic import BaseModel, ConfigDict


class BookCreate(BaseModel):
    """Schema for creating a book."""
    title: str
    author: str | None = None


class BookResponse(BaseModel):
    """Schema for book response."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    author: str | None
    file_path: str
    file_type: str
    total_pages: int | None
    processing_status: str
    created_at: datetime
    updated_at: datetime


class BookListResponse(BaseModel):
    """Schema for book list item."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    title: str
    author: str | None
    file_type: str
    processing_status: str
    created_at: datetime


class ProcessingStatus(BaseModel):
    """Schema for processing status response."""
    book_id: uuid.UUID
    status: str
