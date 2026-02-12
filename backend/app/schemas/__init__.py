"""Pydantic schemas for Socrates API."""

from app.schemas.book import BookCreate, BookResponse, BookListResponse, ProcessingStatus
from app.schemas.framework import FrameworkResponse
from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
    ConversationWithBranches,
    BranchCreate,
    BranchResponse,
    MessageResponse
)
from app.schemas.chat import ChatMessageRequest, ChatMessageResponse

__all__ = [
    "BookCreate",
    "BookResponse",
    "BookListResponse",
    "ProcessingStatus",
    "FrameworkResponse",
    "ConversationCreate",
    "ConversationResponse",
    "ConversationWithBranches",
    "BranchCreate",
    "BranchResponse",
    "MessageResponse",
    "ChatMessageRequest",
    "ChatMessageResponse"
]
