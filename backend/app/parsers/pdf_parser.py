"""PDF parser using PyMuPDF."""

from dataclasses import dataclass
from pathlib import Path
import fitz  # PyMuPDF


@dataclass
class ParsedPage:
    """Represents a parsed page from a PDF."""
    page_number: int
    content: str
    chapter_title: str | None = None


@dataclass
class ParsedBook:
    """Represents a fully parsed book."""
    title: str
    author: str | None
    total_pages: int
    pages: list[ParsedPage]


class PDFParser:
    """Parser for PDF files using PyMuPDF."""

    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)
        self.doc: fitz.Document | None = None

    def parse(self) -> ParsedBook:
        """Parse the PDF file and extract text content."""
        self.doc = fitz.open(self.file_path)

        # Extract metadata
        metadata = self.doc.metadata
        title = metadata.get("title") or self.file_path.stem
        author = metadata.get("author")

        # Parse pages
        pages = []
        current_chapter = None

        for page_num in range(len(self.doc)):
            page = self.doc[page_num]
            text = page.get_text("text")

            # Try to detect chapter titles (simple heuristic)
            chapter_title = self._detect_chapter(text, current_chapter)
            if chapter_title:
                current_chapter = chapter_title

            pages.append(ParsedPage(
                page_number=page_num + 1,  # 1-indexed
                content=text.strip(),
                chapter_title=current_chapter
            ))

        self.doc.close()

        return ParsedBook(
            title=title,
            author=author,
            total_pages=len(pages),
            pages=pages
        )

    def _detect_chapter(self, text: str, current_chapter: str | None) -> str | None:
        """
        Simple heuristic to detect chapter titles.
        Looks for lines starting with 'Chapter' or all-caps short lines.
        """
        lines = text.split('\n')
        for line in lines[:5]:  # Check first 5 lines of page
            line = line.strip()
            if not line:
                continue

            # Check for "Chapter X" pattern
            if line.lower().startswith("chapter "):
                return line

            # Check for short all-caps lines (potential titles)
            if (
                len(line) < 100 and
                len(line) > 3 and
                line.isupper() and
                not line.startswith("PAGE") and
                not line.isdigit()
            ):
                return line.title()

        return None

    def extract_toc(self) -> list[dict]:
        """Extract table of contents if available."""
        if not self.doc:
            self.doc = fitz.open(self.file_path)

        toc = self.doc.get_toc()
        return [
            {
                "level": item[0],
                "title": item[1],
                "page": item[2]
            }
            for item in toc
        ]
