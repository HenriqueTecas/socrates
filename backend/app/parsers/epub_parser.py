"""EPUB parser using ebooklib and BeautifulSoup."""

from dataclasses import dataclass
from pathlib import Path
import ebooklib
from ebooklib import epub
from bs4 import BeautifulSoup


@dataclass
class ParsedChapter:
    """Represents a parsed chapter from an EPUB."""
    chapter_index: int
    title: str | None
    content: str


@dataclass
class ParsedEPUB:
    """Represents a fully parsed EPUB book."""
    title: str
    author: str | None
    chapters: list[ParsedChapter]


class EPUBParser:
    """Parser for EPUB files using ebooklib."""

    def __init__(self, file_path: str | Path):
        self.file_path = Path(file_path)
        self.book: epub.EpubBook | None = None

    def parse(self) -> ParsedEPUB:
        """Parse the EPUB file and extract text content."""
        self.book = epub.read_epub(str(self.file_path))

        # Extract metadata
        title = self.book.get_metadata('DC', 'title')
        title = title[0][0] if title else self.file_path.stem

        author = self.book.get_metadata('DC', 'creator')
        author = author[0][0] if author else None

        # Parse chapters
        chapters = []
        chapter_index = 0

        for item in self.book.get_items():
            if item.get_type() == ebooklib.ITEM_DOCUMENT:
                content = self._extract_text(item.get_content())
                if content.strip():  # Only include non-empty chapters
                    chapter_title = self._extract_chapter_title(item)
                    chapters.append(ParsedChapter(
                        chapter_index=chapter_index,
                        title=chapter_title,
                        content=content
                    ))
                    chapter_index += 1

        return ParsedEPUB(
            title=title,
            author=author,
            chapters=chapters
        )

    def _extract_text(self, html_content: bytes) -> str:
        """Extract clean text from HTML content."""
        soup = BeautifulSoup(html_content, 'lxml')

        # Remove script and style elements
        for element in soup(["script", "style", "nav"]):
            element.decompose()

        # Get text with proper spacing
        text = soup.get_text(separator='\n')

        # Clean up whitespace
        lines = [line.strip() for line in text.split('\n')]
        text = '\n'.join(line for line in lines if line)

        return text

    def _extract_chapter_title(self, item: epub.EpubItem) -> str | None:
        """Try to extract chapter title from the content."""
        soup = BeautifulSoup(item.get_content(), 'lxml')

        # Look for common title elements
        for tag in ['h1', 'h2', 'h3', 'title']:
            element = soup.find(tag)
            if element:
                title = element.get_text().strip()
                if title and len(title) < 200:  # Sanity check
                    return title

        # Try the item's title attribute
        if hasattr(item, 'title') and item.title:
            return item.title

        return None

    def get_toc(self) -> list[dict]:
        """Extract table of contents."""
        if not self.book:
            self.book = epub.read_epub(str(self.file_path))

        toc = []

        def process_toc_item(item, level=1):
            if isinstance(item, tuple):
                # Navigation point with children
                section, children = item
                toc.append({
                    "level": level,
                    "title": section.title,
                    "href": section.href if hasattr(section, 'href') else None
                })
                for child in children:
                    process_toc_item(child, level + 1)
            elif hasattr(item, 'title'):
                toc.append({
                    "level": level,
                    "title": item.title,
                    "href": item.href if hasattr(item, 'href') else None
                })

        for item in self.book.toc:
            process_toc_item(item)

        return toc
