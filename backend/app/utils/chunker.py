"""Semantic text chunking for book content."""

from dataclasses import dataclass
import re
from typing import Generator


@dataclass
class TextChunk:
    """Represents a chunk of text with metadata."""
    content: str
    chunk_index: int
    page_number: int | None = None
    chapter_title: str | None = None
    token_estimate: int = 0


class SemanticChunker:
    """
    Semantic chunker that splits text while preserving meaning.
    Tries to split at natural boundaries like paragraphs and sentences.
    """

    def __init__(
        self,
        chunk_size: int = 512,
        chunk_overlap: int = 50,
        min_chunk_size: int = 100
    ):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.min_chunk_size = min_chunk_size

        # Approximate tokens per character (conservative estimate)
        self.chars_per_token = 4

    def estimate_tokens(self, text: str) -> int:
        """Estimate the number of tokens in a text."""
        return len(text) // self.chars_per_token

    def chunk_text(
        self,
        text: str,
        page_number: int | None = None,
        chapter_title: str | None = None
    ) -> Generator[TextChunk, None, None]:
        """
        Split text into semantic chunks.
        Yields TextChunk objects with metadata.
        """
        if not text.strip():
            return

        # Split into paragraphs first
        paragraphs = self._split_into_paragraphs(text)

        current_chunk = ""
        chunk_index = 0

        for paragraph in paragraphs:
            paragraph = paragraph.strip()
            if not paragraph:
                continue

            # If paragraph alone exceeds chunk size, split it further
            if self.estimate_tokens(paragraph) > self.chunk_size:
                # Yield current chunk if exists
                if current_chunk:
                    yield TextChunk(
                        content=current_chunk.strip(),
                        chunk_index=chunk_index,
                        page_number=page_number,
                        chapter_title=chapter_title,
                        token_estimate=self.estimate_tokens(current_chunk)
                    )
                    chunk_index += 1
                    current_chunk = ""

                # Split long paragraph into sentences
                for sentence_chunk in self._split_long_paragraph(paragraph):
                    yield TextChunk(
                        content=sentence_chunk.strip(),
                        chunk_index=chunk_index,
                        page_number=page_number,
                        chapter_title=chapter_title,
                        token_estimate=self.estimate_tokens(sentence_chunk)
                    )
                    chunk_index += 1
            else:
                # Check if adding paragraph exceeds chunk size
                potential_chunk = current_chunk + "\n\n" + paragraph if current_chunk else paragraph

                if self.estimate_tokens(potential_chunk) > self.chunk_size:
                    # Yield current chunk
                    if current_chunk:
                        yield TextChunk(
                            content=current_chunk.strip(),
                            chunk_index=chunk_index,
                            page_number=page_number,
                            chapter_title=chapter_title,
                            token_estimate=self.estimate_tokens(current_chunk)
                        )
                        chunk_index += 1

                    # Start new chunk with overlap
                    overlap_text = self._get_overlap(current_chunk)
                    current_chunk = overlap_text + paragraph if overlap_text else paragraph
                else:
                    current_chunk = potential_chunk

        # Yield remaining chunk
        if current_chunk and self.estimate_tokens(current_chunk) >= self.min_chunk_size // self.chars_per_token:
            yield TextChunk(
                content=current_chunk.strip(),
                chunk_index=chunk_index,
                page_number=page_number,
                chapter_title=chapter_title,
                token_estimate=self.estimate_tokens(current_chunk)
            )

    def _split_into_paragraphs(self, text: str) -> list[str]:
        """Split text into paragraphs."""
        # Split on double newlines or multiple spaces followed by newline
        paragraphs = re.split(r'\n\s*\n|\n{2,}', text)
        return [p.strip() for p in paragraphs if p.strip()]

    def _split_long_paragraph(self, paragraph: str) -> Generator[str, None, None]:
        """Split a long paragraph into smaller chunks by sentences."""
        sentences = self._split_into_sentences(paragraph)

        current_chunk = ""
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue

            potential_chunk = current_chunk + " " + sentence if current_chunk else sentence

            if self.estimate_tokens(potential_chunk) > self.chunk_size:
                if current_chunk:
                    yield current_chunk.strip()
                    overlap_text = self._get_overlap(current_chunk)
                    current_chunk = overlap_text + sentence if overlap_text else sentence
                else:
                    # Single sentence exceeds chunk size, yield as-is
                    yield sentence
                    current_chunk = ""
            else:
                current_chunk = potential_chunk

        if current_chunk:
            yield current_chunk.strip()

    def _split_into_sentences(self, text: str) -> list[str]:
        """Split text into sentences."""
        # Simple sentence splitting on common terminators
        sentence_pattern = r'(?<=[.!?])\s+(?=[A-Z])'
        sentences = re.split(sentence_pattern, text)
        return sentences

    def _get_overlap(self, text: str) -> str:
        """Get the overlap portion from the end of a text."""
        if not text:
            return ""

        # Get approximately overlap_tokens worth of text from the end
        target_chars = self.chunk_overlap * self.chars_per_token

        if len(text) <= target_chars:
            return text + " "

        # Try to break at sentence boundary
        overlap_text = text[-target_chars:]
        sentence_break = overlap_text.find('. ')

        if sentence_break > 0 and sentence_break < len(overlap_text) - 10:
            return overlap_text[sentence_break + 2:] + " "

        return overlap_text + " "


def chunk_pages(
    pages: list[dict],
    chunk_size: int = 512,
    chunk_overlap: int = 50
) -> list[TextChunk]:
    """
    Chunk a list of pages into text chunks.

    Args:
        pages: List of dicts with 'content', 'page_number', 'chapter_title'
        chunk_size: Target chunk size in tokens
        chunk_overlap: Overlap between chunks in tokens

    Returns:
        List of TextChunk objects
    """
    chunker = SemanticChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    all_chunks = []

    for page in pages:
        chunks = list(chunker.chunk_text(
            text=page.get('content', ''),
            page_number=page.get('page_number'),
            chapter_title=page.get('chapter_title')
        ))
        all_chunks.extend(chunks)

    # Re-index chunks sequentially
    for i, chunk in enumerate(all_chunks):
        chunk.chunk_index = i

    return all_chunks
