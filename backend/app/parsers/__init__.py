"""Book parsers for PDF and EPUB formats."""

from app.parsers.pdf_parser import PDFParser
from app.parsers.epub_parser import EPUBParser

__all__ = ["PDFParser", "EPUBParser"]
