"""Chat API endpoints for Socratic dialogue."""

import uuid
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.chat import ChatMessageRequest, ChatMessageResponse
from app.services.chat_service import ChatService

router = APIRouter()


@router.post("/{conversation_id}/message", response_model=ChatMessageResponse)
async def send_message(
    conversation_id: uuid.UUID,
    request: ChatMessageRequest,
    db: AsyncSession = Depends(get_db)
):
    """Send a message and get a response (non-streaming)."""
    chat_service = ChatService(db)

    try:
        response = await chat_service.process_message(
            conversation_id=conversation_id,
            user_message=request.content,
            branch_id=request.branch_id
        )
        return response
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/{conversation_id}/message/stream")
async def send_message_stream(
    conversation_id: uuid.UUID,
    request: ChatMessageRequest,
    db: AsyncSession = Depends(get_db)
):
    """Send a message and get a streaming response (SSE)."""
    chat_service = ChatService(db)

    try:
        return StreamingResponse(
            chat_service.process_message_stream(
                conversation_id=conversation_id,
                user_message=request.content,
                branch_id=request.branch_id
            ),
            media_type="text/event-stream",
            headers={
                "Cache-Control": "no-cache",
                "Connection": "keep-alive",
            }
        )
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
