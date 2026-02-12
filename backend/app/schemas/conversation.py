"""Pydantic schemas for conversations and messages."""

import uuid
from datetime import datetime
from typing import Any
from pydantic import BaseModel, ConfigDict


class ConversationCreate(BaseModel):
    """Schema for creating a conversation."""
    book_id: uuid.UUID
    title: str | None = None


class ConversationResponse(BaseModel):
    """Schema for conversation response."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    book_id: uuid.UUID
    title: str | None
    active_branch_id: uuid.UUID | None
    created_at: datetime


class BranchCreate(BaseModel):
    """Schema for creating a branch."""
    branch_point_message_id: uuid.UUID
    name: str | None = None


class BranchResponse(BaseModel):
    """Schema for branch response."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    conversation_id: uuid.UUID
    parent_branch_id: uuid.UUID | None
    branch_point_message_id: uuid.UUID | None
    name: str | None
    created_at: datetime


class ConversationWithBranches(ConversationResponse):
    """Schema for conversation with branches."""
    branches: list[BranchResponse]


class MessageResponse(BaseModel):
    """Schema for message response."""
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    conversation_id: uuid.UUID
    branch_id: uuid.UUID
    role: str
    content: str
    retrieved_chunks: list[dict[str, Any]] | None
    framework_context_used: dict[str, Any] | None
    created_at: datetime
