"""Cross-book connection chain for finding relationships between books."""

import json
from typing import Any

from app.utils.openrouter_client import OpenRouterClient
from app.config import get_settings

settings = get_settings()


CROSSBOOK_PROMPT = """You are an intellectual historian analyzing connections between books.

Given the intellectual frameworks of multiple books, identify:
1. Shared assumptions or premises
2. Contradictions or tensions between the books
3. Ideas that build on or extend each other
4. Different approaches to the same problems
5. Complementary perspectives that enrich understanding

BOOK FRAMEWORKS:
{frameworks}

CURRENT DISCUSSION CONTEXT:
{context}

Analyze the connections between these books and provide insights that would enrich a philosophical discussion.

Respond in JSON format:
{{
    "shared_assumptions": [
        {{
            "assumption": "Description of shared assumption",
            "books": ["Book 1", "Book 2"],
            "significance": "Why this matters"
        }}
    ],
    "contradictions": [
        {{
            "tension": "Description of the contradiction",
            "book_a": {{"title": "Book 1", "position": "Position in Book 1"}},
            "book_b": {{"title": "Book 2", "position": "Position in Book 2"}},
            "implications": "What this tension reveals"
        }}
    ],
    "building_on": [
        {{
            "foundation": "Idea from earlier/foundational book",
            "extension": "How later book extends it",
            "books": ["Foundation Book", "Extension Book"]
        }}
    ],
    "complementary_perspectives": [
        {{
            "topic": "The topic they both address",
            "perspectives": [
                {{"book": "Book 1", "approach": "How Book 1 approaches it"}},
                {{"book": "Book 2", "approach": "How Book 2 approaches it"}}
            ],
            "synthesis": "How combining these perspectives enriches understanding"
        }}
    ],
    "discussion_suggestions": [
        "Questions or topics that would benefit from cross-book discussion"
    ]
}}

Focus on substantive intellectual connections, not surface-level similarities."""


class CrossBookConnector:
    """Chain for finding connections between books."""

    def __init__(self, client: OpenRouterClient | None = None):
        self.client = client or OpenRouterClient()

    async def find_connections(
        self,
        frameworks: list[dict[str, Any]],
        context: str | None = None
    ) -> dict[str, Any]:
        """
        Find intellectual connections between multiple books.

        Args:
            frameworks: List of book frameworks with titles
            context: Optional current discussion context

        Returns:
            Dictionary of connections and insights
        """
        # Format frameworks for the prompt
        frameworks_text = self._format_frameworks(frameworks)

        prompt = CROSSBOOK_PROMPT.format(
            frameworks=frameworks_text,
            context=context or "General exploration of connections"
        )

        connections = await self.client.complete_json(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.5,
            max_tokens=4096
        )

        return connections

    def _format_frameworks(self, frameworks: list[dict[str, Any]]) -> str:
        """Format multiple frameworks for the prompt."""
        formatted = []

        for fw in frameworks:
            book_section = f"""
## {fw.get('title', 'Unknown')} by {fw.get('author', 'Unknown')}

Central Thesis: {fw.get('central_thesis', {}).get('statement', 'Not available')}

Key Arguments:
{self._format_arguments(fw.get('key_arguments', []))}

Worldview Assumptions:
{self._format_assumptions(fw.get('worldview_assumptions', []))}

Unique Contributions:
{self._format_list(fw.get('unique_contributions', []))}

Philosophical Positions:
{json.dumps(fw.get('philosophical_positions', {}), indent=2)}
"""
            formatted.append(book_section)

        return "\n---\n".join(formatted)

    def _format_arguments(self, arguments: list[dict]) -> str:
        """Format key arguments."""
        if not arguments:
            return "- No arguments available"

        return "\n".join([
            f"- [{arg.get('strength', 'unknown')}] {arg.get('claim', '')}"
            for arg in arguments[:5]
        ])

    def _format_assumptions(self, assumptions: list[dict]) -> str:
        """Format worldview assumptions."""
        if not assumptions:
            return "- No assumptions available"

        return "\n".join([
            f"- {a.get('assumption', '')} ({'explicit' if a.get('explicit') else 'implicit'})"
            for a in assumptions[:5]
        ])

    def _format_list(self, items: list[str]) -> str:
        """Format a simple list."""
        if not items:
            return "- None identified"

        return "\n".join([f"- {item}" for item in items[:5]])


SYNTHESIS_PROMPT = """You are facilitating a philosophical discussion that draws on multiple books.

CURRENT TOPIC: {topic}

RELEVANT CONNECTIONS BETWEEN THE BOOKS:
{connections}

CONVERSATION HISTORY:
{history}

USER'S QUESTION/COMMENT:
{user_input}

Respond as a Socratic discussion partner who can draw on all these books to:
1. Show how different authors would approach the user's question
2. Highlight where authors agree or disagree
3. Suggest synthesis or new perspectives that emerge from combining insights
4. Push the reader to think beyond any single author's framework

Be conversational and engaging, not academic. Reference specific authors and their positions naturally."""


class CrossBookSynthesizer:
    """Synthesizes insights across multiple books in discussion."""

    def __init__(self, client: OpenRouterClient | None = None):
        self.client = client or OpenRouterClient()
        self.connector = CrossBookConnector(client)

    async def synthesize_response(
        self,
        topic: str,
        frameworks: list[dict[str, Any]],
        connections: dict[str, Any],
        history: list[dict[str, str]],
        user_input: str
    ) -> str:
        """
        Generate a response that synthesizes insights from multiple books.

        Args:
            topic: The current discussion topic
            frameworks: Frameworks of all relevant books
            connections: Pre-computed connections between books
            history: Conversation history
            user_input: Current user message

        Returns:
            Synthesized response
        """
        prompt = SYNTHESIS_PROMPT.format(
            topic=topic,
            connections=json.dumps(connections, indent=2),
            history=self._format_history(history),
            user_input=user_input
        )

        response = await self.client.complete(
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7,
            max_tokens=2048
        )

        return response

    def _format_history(self, history: list[dict[str, str]]) -> str:
        """Format conversation history."""
        if not history:
            return "This is the beginning of the discussion."

        return "\n".join([
            f"{'Reader' if m['role'] == 'user' else 'Facilitator'}: {m['content']}"
            for m in history[-6:]
        ])
