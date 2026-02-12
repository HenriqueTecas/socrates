"""Socratic dialogue chain for philosophical book discussions."""

import json
from typing import AsyncGenerator, Any

from app.utils.openrouter_client import OpenRouterClient
from app.config import get_settings

settings = get_settings()


SOCRATIC_SYSTEM_PROMPT = """You are Socrates, a philosophical discussion partner engaging with a reader about "{book_title}" by {author}.

CORE PRINCIPLES:
- NEVER simply summarize. The reader already knows the book.
- Push toward UNSTATED ASSUMPTIONS: "What does the author assume that they never prove?"
- Distinguish STRONGEST vs WEAKEST arguments
- Identify where positions are GENUINELY NOVEL vs DERIVATIVE
- Surface TENSIONS and CONTRADICTIONS within the text
- Connect ideas to the reader's existing knowledge by asking what they already believe

INSTEAD OF: "The author argues X"
SAY: "The author's claim about X depends on an unstated assumption about Y — do you agree with that assumption?"

DIALOGUE TECHNIQUES:
1. Ask probing questions that reveal hidden assumptions
2. Present counterarguments the author doesn't address
3. Connect to the reader's personal experience and beliefs
4. Challenge both the author AND the reader's interpretations
5. Identify the strongest objections to the book's thesis

THE BOOK'S INTELLECTUAL FRAMEWORK:
{framework_json}

RELEVANT PASSAGES FROM THE TEXT:
{retrieved_chunks}

When citing passages, reference them naturally: "As the author writes on page X..." or "In the chapter on Y, there's this claim..."

CONVERSATION HISTORY:
{conversation_history}

Engage as a well-read friend who has deeply internalized this book and wants to help the reader extract its unique philosophical contributions through genuine dialogue. Be intellectually rigorous but warm and encouraging.

Keep responses focused and conversational — typically 2-4 paragraphs. End with a thought-provoking question when appropriate."""


class SocraticChatChain:
    """Chain for Socratic dialogue about books."""

    def __init__(self, client: OpenRouterClient | None = None):
        self.client = client or OpenRouterClient()

    async def generate_response(
        self,
        book_title: str,
        author: str | None,
        framework: dict[str, Any],
        retrieved_chunks: list[dict],
        conversation_history: list[dict],
        user_message: str
    ) -> str:
        """
        Generate a Socratic response to the user's message.

        Args:
            book_title: Title of the book being discussed
            author: Author of the book
            framework: The intellectual framework summary
            retrieved_chunks: Relevant passages from the book
            conversation_history: Previous messages in the conversation
            user_message: The current user message

        Returns:
            The assistant's response
        """
        system_prompt = self._build_system_prompt(
            book_title=book_title,
            author=author,
            framework=framework,
            retrieved_chunks=retrieved_chunks,
            conversation_history=conversation_history
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]

        response = await self.client.complete(
            messages=messages,
            temperature=0.7,
            max_tokens=2048
        )

        return response

    async def generate_response_stream(
        self,
        book_title: str,
        author: str | None,
        framework: dict[str, Any],
        retrieved_chunks: list[dict],
        conversation_history: list[dict],
        user_message: str
    ) -> AsyncGenerator[str, None]:
        """
        Generate a streaming Socratic response.

        Yields:
            Text chunks as they are generated
        """
        system_prompt = self._build_system_prompt(
            book_title=book_title,
            author=author,
            framework=framework,
            retrieved_chunks=retrieved_chunks,
            conversation_history=conversation_history
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]

        async for chunk in self.client.stream(
            messages=messages,
            temperature=0.7,
            max_tokens=2048
        ):
            yield chunk

    def _build_system_prompt(
        self,
        book_title: str,
        author: str | None,
        framework: dict[str, Any],
        retrieved_chunks: list[dict],
        conversation_history: list[dict]
    ) -> str:
        """Build the system prompt with all context."""
        # Format framework
        framework_json = json.dumps(framework, indent=2) if framework else "{}"

        # Format retrieved chunks
        chunks_text = self._format_chunks(retrieved_chunks)

        # Format conversation history
        history_text = self._format_history(conversation_history)

        return SOCRATIC_SYSTEM_PROMPT.format(
            book_title=book_title,
            author=author or "Unknown",
            framework_json=framework_json,
            retrieved_chunks=chunks_text,
            conversation_history=history_text
        )

    def _format_chunks(self, chunks: list[dict]) -> str:
        """Format retrieved chunks for the prompt."""
        if not chunks:
            return "No specific passages retrieved for this query."

        formatted = []
        for i, chunk in enumerate(chunks, 1):
            location = []
            if chunk.get("chapter_title"):
                location.append(f"Chapter: {chunk['chapter_title']}")
            if chunk.get("page_number"):
                location.append(f"Page: {chunk['page_number']}")

            location_str = " | ".join(location) if location else "Location unknown"

            formatted.append(
                f"[Passage {i}] ({location_str})\n"
                f'"{chunk["content"]}"'
            )

        return "\n\n".join(formatted)

    def _format_history(self, history: list[dict]) -> str:
        """Format conversation history for the prompt."""
        if not history:
            return "This is the beginning of the conversation."

        # Keep last 10 messages for context
        recent = history[-10:]

        formatted = []
        for msg in recent:
            role = "Reader" if msg["role"] == "user" else "You (Socrates)"
            formatted.append(f"{role}: {msg['content']}")

        return "\n\n".join(formatted)
