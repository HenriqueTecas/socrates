"""Service for managing chat conversations."""

import uuid
import json
from typing import AsyncGenerator, Any
from datetime import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models import Conversation, Branch, Message, Book
from app.services.retrieval_service import RetrievalService
from app.services.framework_service import FrameworkService
from app.chains.socratic_chat import SocraticChatChain
from app.schemas.chat import ChatMessageResponse, RetrievedChunk


class ChatService:
    """Service for handling chat conversations."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.retrieval_service = RetrievalService(db)
        self.framework_service = FrameworkService(db)
        self.chat_chain = SocraticChatChain()

    async def process_message(
        self,
        conversation_id: uuid.UUID,
        user_message: str,
        branch_id: uuid.UUID | None = None
    ) -> ChatMessageResponse:
        """
        Process a user message and generate a response.

        Args:
            conversation_id: UUID of the conversation
            user_message: The user's message
            branch_id: Optional branch ID (uses active branch if not specified)

        Returns:
            ChatMessageResponse with the assistant's reply
        """
        # Get conversation with book
        result = await self.db.execute(
            select(Conversation)
            .options(selectinload(Conversation.book))
            .where(Conversation.id == conversation_id)
        )
        conversation = result.scalar_one_or_none()
        if not conversation:
            raise ValueError(f"Conversation {conversation_id} not found")

        book = conversation.book
        target_branch_id = branch_id or conversation.active_branch_id

        if not target_branch_id:
            raise ValueError("No active branch for conversation")

        # Get conversation history
        history = await self._get_conversation_history(
            conversation_id,
            target_branch_id
        )

        # Retrieve relevant chunks
        retrieved_chunks = await self.retrieval_service.retrieve_multi_level(
            book_id=book.id,
            query=user_message,
            chunks_per_level=2
        )

        # Get framework summary
        framework = await self.framework_service.get_framework_summary(book.id)

        # Save user message
        user_msg = Message(
            conversation_id=conversation_id,
            branch_id=target_branch_id,
            role="user",
            content=user_message
        )
        self.db.add(user_msg)
        await self.db.flush()

        # Generate response
        response_content = await self.chat_chain.generate_response(
            book_title=book.title,
            author=book.author,
            framework=framework or {},
            retrieved_chunks=retrieved_chunks,
            conversation_history=history,
            user_message=user_message
        )

        # Prepare retrieved chunks for storage
        chunks_for_storage = [
            {
                "chunk_id": str(c["chunk_id"]),
                "content": c["content"][:500],  # Truncate for storage
                "page_number": c["page_number"],
                "chapter_title": c["chapter_title"],
                "relevance_score": c["relevance_score"],
                "raptor_level": c["raptor_level"]
            }
            for c in retrieved_chunks
        ]

        # Save assistant message
        assistant_msg = Message(
            conversation_id=conversation_id,
            branch_id=target_branch_id,
            role="assistant",
            content=response_content,
            retrieved_chunks=chunks_for_storage,
            framework_context_used=framework
        )
        self.db.add(assistant_msg)
        await self.db.commit()

        return ChatMessageResponse(
            message_id=assistant_msg.id,
            conversation_id=conversation_id,
            branch_id=target_branch_id,
            role="assistant",
            content=response_content,
            retrieved_chunks=[
                RetrievedChunk(
                    chunk_id=uuid.UUID(c["chunk_id"]),
                    content=c["content"],
                    page_number=c["page_number"],
                    chapter_title=c["chapter_title"],
                    relevance_score=c["relevance_score"],
                    raptor_level=c["raptor_level"]
                )
                for c in chunks_for_storage
            ],
            framework_context_used=framework,
            created_at=assistant_msg.created_at
        )

    async def process_message_stream(
        self,
        conversation_id: uuid.UUID,
        user_message: str,
        branch_id: uuid.UUID | None = None
    ) -> AsyncGenerator[str, None]:
        """
        Process a user message and stream the response.

        Yields:
            SSE formatted events
        """
        # Get conversation with book
        result = await self.db.execute(
            select(Conversation)
            .options(selectinload(Conversation.book))
            .where(Conversation.id == conversation_id)
        )
        conversation = result.scalar_one_or_none()
        if not conversation:
            yield f"data: {json.dumps({'error': 'Conversation not found'})}\n\n"
            return

        book = conversation.book
        target_branch_id = branch_id or conversation.active_branch_id

        if not target_branch_id:
            yield f"data: {json.dumps({'error': 'No active branch'})}\n\n"
            return

        # Get conversation history
        history = await self._get_conversation_history(
            conversation_id,
            target_branch_id
        )

        # Retrieve relevant chunks
        retrieved_chunks = await self.retrieval_service.retrieve_multi_level(
            book_id=book.id,
            query=user_message,
            chunks_per_level=2
        )

        # Get framework summary
        framework = await self.framework_service.get_framework_summary(book.id)

        # Save user message
        user_msg = Message(
            conversation_id=conversation_id,
            branch_id=target_branch_id,
            role="user",
            content=user_message
        )
        self.db.add(user_msg)
        await self.db.flush()

        # Send retrieved chunks info
        chunks_for_storage = [
            {
                "chunk_id": str(c["chunk_id"]),
                "content": c["content"][:500],
                "page_number": c["page_number"],
                "chapter_title": c["chapter_title"],
                "relevance_score": c["relevance_score"],
                "raptor_level": c["raptor_level"]
            }
            for c in retrieved_chunks
        ]

        yield f"data: {json.dumps({'type': 'sources', 'chunks': chunks_for_storage})}\n\n"

        # Stream response
        full_response = ""
        async for chunk in self.chat_chain.generate_response_stream(
            book_title=book.title,
            author=book.author,
            framework=framework or {},
            retrieved_chunks=retrieved_chunks,
            conversation_history=history,
            user_message=user_message
        ):
            full_response += chunk
            yield f"data: {json.dumps({'type': 'content', 'content': chunk})}\n\n"

        # Save assistant message
        assistant_msg = Message(
            conversation_id=conversation_id,
            branch_id=target_branch_id,
            role="assistant",
            content=full_response,
            retrieved_chunks=chunks_for_storage,
            framework_context_used=framework
        )
        self.db.add(assistant_msg)
        await self.db.commit()

        # Send completion event
        yield f"data: {json.dumps({'type': 'done', 'message_id': str(assistant_msg.id)})}\n\n"

    async def _get_conversation_history(
        self,
        conversation_id: uuid.UUID,
        branch_id: uuid.UUID
    ) -> list[dict[str, str]]:
        """Get the conversation history for context."""
        # Build the message chain by walking up branch parents
        messages = []
        current_branch_id = branch_id

        while current_branch_id:
            # Get branch info
            result = await self.db.execute(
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

            # If we have a parent branch, only get messages after branch point
            if branch.parent_branch_id and branch.branch_point_message_id:
                result = await self.db.execute(
                    select(Message).where(Message.id == branch.branch_point_message_id)
                )
                branch_point = result.scalar_one_or_none()
                if branch_point:
                    query = query.where(Message.created_at > branch_point.created_at)

            result = await self.db.execute(query)
            branch_messages = result.scalars().all()

            # Prepend messages (we're walking backwards)
            new_messages = [
                {"role": m.role, "content": m.content}
                for m in branch_messages
            ]
            messages = new_messages + messages

            current_branch_id = branch.parent_branch_id

        return messages
