"""Conversations API endpoints."""

import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models import Conversation, Branch, Message, Book
from app.schemas.conversation import (
    ConversationCreate,
    ConversationResponse,
    ConversationWithBranches,
    BranchCreate,
    BranchResponse,
    MessageResponse
)

router = APIRouter()


@router.post("", response_model=ConversationResponse)
async def create_conversation(
    data: ConversationCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new conversation for a book."""
    # Verify book exists
    result = await db.execute(select(Book).where(Book.id == data.book_id))
    book = result.scalar_one_or_none()
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    # Create conversation
    conversation = Conversation(
        book_id=data.book_id,
        title=data.title or f"Discussion: {book.title}"
    )
    db.add(conversation)
    await db.flush()

    # Create initial branch
    branch = Branch(
        conversation_id=conversation.id,
        name="main"
    )
    db.add(branch)
    await db.flush()

    # Set active branch
    conversation.active_branch_id = branch.id
    await db.commit()

    return ConversationResponse(
        id=conversation.id,
        book_id=conversation.book_id,
        title=conversation.title,
        active_branch_id=conversation.active_branch_id,
        created_at=conversation.created_at
    )


@router.get("", response_model=list[ConversationResponse])
async def list_conversations(
    book_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db)
):
    """List all conversations, optionally filtered by book."""
    query = select(Conversation)
    if book_id:
        query = query.where(Conversation.book_id == book_id)
    query = query.order_by(Conversation.created_at.desc())

    result = await db.execute(query)
    conversations = result.scalars().all()

    return [
        ConversationResponse(
            id=c.id,
            book_id=c.book_id,
            title=c.title,
            active_branch_id=c.active_branch_id,
            created_at=c.created_at
        )
        for c in conversations
    ]


@router.get("/{conversation_id}", response_model=ConversationWithBranches)
async def get_conversation(
    conversation_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Get conversation with all branches."""
    result = await db.execute(
        select(Conversation)
        .options(selectinload(Conversation.branches))
        .where(Conversation.id == conversation_id)
    )
    conversation = result.scalar_one_or_none()

    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    return ConversationWithBranches(
        id=conversation.id,
        book_id=conversation.book_id,
        title=conversation.title,
        active_branch_id=conversation.active_branch_id,
        created_at=conversation.created_at,
        branches=[
            BranchResponse(
                id=b.id,
                conversation_id=b.conversation_id,
                parent_branch_id=b.parent_branch_id,
                branch_point_message_id=b.branch_point_message_id,
                name=b.name,
                created_at=b.created_at
            )
            for b in conversation.branches
        ]
    )


@router.get("/{conversation_id}/messages", response_model=list[MessageResponse])
async def get_messages(
    conversation_id: uuid.UUID,
    branch_id: uuid.UUID | None = None,
    db: AsyncSession = Depends(get_db)
):
    """Get messages for a conversation, optionally filtered by branch."""
    # Get conversation to find active branch if not specified
    result = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    target_branch_id = branch_id or conversation.active_branch_id

    # Build the message chain by walking up branch parents
    messages = []
    current_branch_id = target_branch_id

    while current_branch_id:
        # Get branch info
        result = await db.execute(
            select(Branch).where(Branch.id == current_branch_id)
        )
        branch = result.scalar_one_or_none()
        if not branch:
            break

        # Get messages for this branch
        query = (
            select(Message)
            .where(Message.branch_id == current_branch_id)
            .order_by(Message.created_at)
        )

        # If we're not on the first branch (have parent), only get messages after branch point
        if branch.parent_branch_id and branch.branch_point_message_id:
            result = await db.execute(
                select(Message).where(Message.id == branch.branch_point_message_id)
            )
            branch_point = result.scalar_one_or_none()
            if branch_point:
                query = query.where(Message.created_at > branch_point.created_at)

        result = await db.execute(query)
        branch_messages = result.scalars().all()

        # Prepend messages (we're walking backwards)
        messages = list(branch_messages) + messages

        current_branch_id = branch.parent_branch_id

    return [
        MessageResponse(
            id=m.id,
            conversation_id=m.conversation_id,
            branch_id=m.branch_id,
            role=m.role,
            content=m.content,
            retrieved_chunks=m.retrieved_chunks,
            framework_context_used=m.framework_context_used,
            created_at=m.created_at
        )
        for m in messages
    ]


@router.post("/{conversation_id}/branches", response_model=BranchResponse)
async def create_branch(
    conversation_id: uuid.UUID,
    data: BranchCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new branch from a specific message."""
    # Verify conversation exists
    result = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Verify message exists and belongs to conversation
    result = await db.execute(
        select(Message).where(
            Message.id == data.branch_point_message_id,
            Message.conversation_id == conversation_id
        )
    )
    message = result.scalar_one_or_none()
    if not message:
        raise HTTPException(status_code=404, detail="Message not found")

    # Create branch
    branch = Branch(
        conversation_id=conversation_id,
        parent_branch_id=message.branch_id,
        branch_point_message_id=data.branch_point_message_id,
        name=data.name
    )
    db.add(branch)
    await db.commit()

    return BranchResponse(
        id=branch.id,
        conversation_id=branch.conversation_id,
        parent_branch_id=branch.parent_branch_id,
        branch_point_message_id=branch.branch_point_message_id,
        name=branch.name,
        created_at=branch.created_at
    )


@router.put("/{conversation_id}/active-branch/{branch_id}")
async def switch_branch(
    conversation_id: uuid.UUID,
    branch_id: uuid.UUID,
    db: AsyncSession = Depends(get_db)
):
    """Switch the active branch of a conversation."""
    # Verify conversation and branch exist
    result = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    conversation = result.scalar_one_or_none()
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    result = await db.execute(
        select(Branch).where(
            Branch.id == branch_id,
            Branch.conversation_id == conversation_id
        )
    )
    branch = result.scalar_one_or_none()
    if not branch:
        raise HTTPException(status_code=404, detail="Branch not found")

    conversation.active_branch_id = branch_id
    await db.commit()

    return {"message": "Active branch updated", "branch_id": str(branch_id)}
