"""Pydantic schemas for chat messages."""

import uuid
from datetime import datetime
from typing import Any
from pydantic import BaseModel


class ChatMessageRequest(BaseModel):
    """Schema for sending a chat message."""
    content: str
    branch_id: uuid.UUID | None = None


class RetrievedChunk(BaseModel):
    """Schema for a retrieved chunk citation."""
    chunk_id: uuid.UUID
    content: str
    page_number: int | None
    chapter_title: str | None
    relevance_score: float
    raptor_level: int


class ChatMessageResponse(BaseModel):
    """Schema for chat message response."""
    message_id: uuid.UUID
    conversation_id: uuid.UUID
    branch_id: uuid.UUID
    role: str
    content: str
    retrieved_chunks: list[RetrievedChunk]
    framework_context_used: dict[str, Any] | None
    created_at: datetime
