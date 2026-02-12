"""Framework extraction chain for extracting intellectual frameworks from books."""

import json
from typing import Any

from app.utils.openrouter_client import OpenRouterClient
from app.config import get_settings

settings = get_settings()


FRAMEWORK_EXTRACTION_PROMPT = """You are an expert intellectual analyst. Your task is to extract the deep intellectual framework from a book.

This is NOT a summary. You are creating a structured analysis of:
1. The book's core thesis and supporting arguments
2. The unstated assumptions and worldview
3. The unique contributions vs derivative ideas
4. Internal tensions and contradictions
5. The philosophical positions taken

BOOK TITLE: {title}
AUTHOR: {author}

BOOK CONTENT (representative passages):
{content}

Analyze this book and produce a JSON response with the following structure:

{{
    "central_thesis": {{
        "statement": "The core claim of the book in one clear sentence",
        "confidence": 0.0-1.0,
        "supporting_chapters": ["Chapter names or topics that support this"]
    }},
    "key_arguments": [
        {{
            "id": "arg1",
            "claim": "The specific claim being made",
            "evidence_summary": "How the author supports this claim",
            "strength": "strong|moderate|weak",
            "page_references": [],
            "counterarguments": ["Potential objections to this argument"]
        }}
    ],
    "heuristics": [
        {{
            "name": "Name of the mental model or rule",
            "description": "What the heuristic says",
            "application": "When and how to apply it"
        }}
    ],
    "philosophical_positions": {{
        "epistemology": "How does the author think we gain knowledge?",
        "ethics": "What ethical framework does the author assume or argue for?",
        "metaphysics": "What does the author believe about the nature of reality?",
        "political_philosophy": "What political assumptions does the author make?"
    }},
    "worldview_assumptions": [
        {{
            "assumption": "An unstated belief the author takes for granted",
            "explicit": false,
            "implications": "What follows from this assumption"
        }}
    ],
    "unique_contributions": [
        "Ideas or framings that are genuinely novel to this author"
    ],
    "derivative_ideas": [
        {{
            "idea": "An idea that comes from elsewhere",
            "source": "Where it likely originates"
        }}
    ],
    "tensions_contradictions": [
        {{
            "tension": "A contradiction or unresolved tension in the book",
            "locations": ["Where in the book this appears"]
        }}
    ],
    "intellectual_lineage": {{
        "influences": ["Thinkers who influenced this author"],
        "tradition": "The intellectual tradition this belongs to"
    }},
    "strongest_counterarguments": [
        "The best objections to the book's main thesis"
    ],
    "key_vocabulary": [
        {{
            "term": "A key term the author uses",
            "definition": "How the author defines or uses it",
            "significance": "Why this term matters to the argument"
        }}
    ]
}}

Be thorough and critical. Identify weaknesses as well as strengths. Focus on what a thoughtful reader would want to discuss about this book.

Respond with ONLY the JSON, no additional text."""


class FrameworkExtractor:
    """Extracts intellectual frameworks from books using LLM analysis."""

    def __init__(self, client: OpenRouterClient | None = None):
        self.client = client or OpenRouterClient()

    async def extract(
        self,
        title: str,
        author: str | None,
        content: str
    ) -> dict[str, Any]:
        """
        Extract the intellectual framework from book content.

        Args:
            title: Book title
            author: Book author
            content: Representative content from the book

        Returns:
            Structured framework dictionary
        """
        prompt = FRAMEWORK_EXTRACTION_PROMPT.format(
            title=title,
            author=author or "Unknown",
            content=content
        )

        # Use Opus for framework extraction (higher quality)
        framework = await self.client.complete_json(
            messages=[{"role": "user", "content": prompt}],
            model=settings.framework_extraction_model,
            temperature=0.3,
            max_tokens=8192
        )

        # Validate and clean the framework
        return self._validate_framework(framework)

    def _validate_framework(self, framework: dict[str, Any]) -> dict[str, Any]:
        """Validate and clean the extracted framework."""
        # Ensure required fields exist
        if "central_thesis" not in framework:
            framework["central_thesis"] = {
                "statement": "Unable to extract central thesis",
                "confidence": 0.0,
                "supporting_chapters": []
            }

        if "key_arguments" not in framework:
            framework["key_arguments"] = []

        # Ensure key_arguments have IDs
        for i, arg in enumerate(framework.get("key_arguments", [])):
            if "id" not in arg:
                arg["id"] = f"arg{i+1}"

        return framework

    async def extract_from_chunks(
        self,
        title: str,
        author: str | None,
        chunks: list[Any],
        max_content_tokens: int = 50000
    ) -> dict[str, Any]:
        """
        Extract framework from a list of book chunks.
        Selects representative chunks to fit within token limits.

        Args:
            title: Book title
            author: Book author
            chunks: List of BookChunk objects
            max_content_tokens: Maximum tokens to include

        Returns:
            Structured framework dictionary
        """
        # Select representative chunks
        # Prioritize: beginning, middle, end, and RAPTOR summaries
        selected_chunks = self._select_representative_chunks(
            chunks,
            max_content_tokens
        )

        # Combine selected chunks
        content = "\n\n---\n\n".join([c.content for c in selected_chunks])

        return await self.extract(title, author, content)

    def _select_representative_chunks(
        self,
        chunks: list[Any],
        max_tokens: int
    ) -> list[Any]:
        """Select representative chunks that fit within token limits."""
        chars_per_token = 4
        max_chars = max_tokens * chars_per_token

        # Separate by RAPTOR level
        by_level = {}
        for chunk in chunks:
            level = chunk.raptor_level
            if level not in by_level:
                by_level[level] = []
            by_level[level].append(chunk)

        selected = []
        current_chars = 0

        # First, include high-level RAPTOR summaries (if available)
        for level in sorted(by_level.keys(), reverse=True):
            if level > 0:  # RAPTOR summaries
                for chunk in by_level[level]:
                    if current_chars + len(chunk.content) <= max_chars:
                        selected.append(chunk)
                        current_chars += len(chunk.content)

        # Then, include representative original chunks
        original_chunks = by_level.get(0, [])
        if original_chunks:
            # Select from beginning, middle, and end
            n = len(original_chunks)

            # Beginning (first 20%)
            beginning = original_chunks[:max(1, n // 5)]
            # Middle (around 50%)
            mid_start = n // 2 - max(1, n // 10)
            mid_end = n // 2 + max(1, n // 10)
            middle = original_chunks[mid_start:mid_end]
            # End (last 20%)
            end = original_chunks[max(0, n - n // 5):]

            # Interleave selections
            for chunk_list in [beginning, middle, end]:
                for chunk in chunk_list:
                    if current_chars + len(chunk.content) <= max_chars:
                        selected.append(chunk)
                        current_chars += len(chunk.content)

            # Fill remaining space with evenly distributed chunks
            step = max(1, n // 20)
            for i in range(0, n, step):
                chunk = original_chunks[i]
                if chunk not in selected:
                    if current_chars + len(chunk.content) <= max_chars:
                        selected.append(chunk)
                        current_chars += len(chunk.content)

        # Sort by chunk index for coherent reading
        selected.sort(key=lambda c: (c.raptor_level, c.chunk_index))

        return selected
