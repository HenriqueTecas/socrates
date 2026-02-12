"""Service for ingesting and processing books."""

import asyncio
import uuid
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select

from app.models import Book, BookChunk
from app.parsers.pdf_parser import PDFParser
from app.parsers.epub_parser import EPUBParser
from app.utils.chunker import SemanticChunker, TextChunk
from app.utils.embeddings import EmbeddingService
from app.config import get_settings

settings = get_settings()


class IngestionService:
    """Service for processing books into chunks with embeddings."""

    def __init__(self, db: AsyncSession):
        self.db = db
        self.chunker = SemanticChunker(
            chunk_size=settings.chunk_size,
            chunk_overlap=settings.chunk_overlap
        )
        self.embedding_service = EmbeddingService()

    async def process_book(self, book_id: uuid.UUID) -> None:
        """
        Process a book: parse, chunk, embed, and create RAPTOR summaries.
        """
        import logging
        logger = logging.getLogger(__name__)
        print(f"[INGESTION] Starting processing for book {book_id}")
        logger.info(f"Starting processing for book {book_id}")
        
        # Get book
        result = await self.db.execute(
            select(Book).where(Book.id == book_id)
        )
        book = result.scalar_one_or_none()
        if not book:
            raise ValueError(f"Book {book_id} not found")

        try:
            # Update status
            book.processing_status = "processing"
            await self.db.commit()
            print(f"[INGESTION] Status set to processing for book {book_id}")

            # Parse book based on file type
            print(f"[INGESTION] Parsing book {book_id}, type: {book.file_type}")
            if book.file_type == "pdf":
                parsed = PDFParser(book.file_path).parse()
                pages = [
                    {
                        "content": page.content,
                        "page_number": page.page_number,
                        "chapter_title": page.chapter_title
                    }
                    for page in parsed.pages
                ]
                book.total_pages = parsed.total_pages
                if not book.author and parsed.author:
                    book.author = parsed.author
            else:  # epub
                parsed = EPUBParser(book.file_path).parse()
                pages = [
                    {
                        "content": chapter.content,
                        "page_number": chapter.chapter_index + 1,
                        "chapter_title": chapter.title
                    }
                    for chapter in parsed.chapters
                ]
                book.total_pages = len(parsed.chapters)
                if not book.author and parsed.author:
                    book.author = parsed.author

            await self.db.commit()
            print(f"[INGESTION] Book parsed, pages: {len(pages)}")

            # Chunk the content
            print(f"[INGESTION] Chunking content...")
            chunks = self._chunk_content(pages)
            print(f"[INGESTION] Created {len(chunks)} chunks")

            # Generate embeddings in batches
            print(f"[INGESTION] Generating embeddings for {len(chunks)} chunks...")
            chunk_texts = [c.content for c in chunks]
            embeddings = await self.embedding_service.embed_texts_batch(
                chunk_texts,
                batch_size=50
            )
            print(f"[INGESTION] Generated {len(embeddings)} embeddings")

            # Store chunks with embeddings
            for chunk, embedding in zip(chunks, embeddings):
                db_chunk = BookChunk(
                    book_id=book_id,
                    content=chunk.content,
                    chapter_title=chunk.chapter_title,
                    page_number=chunk.page_number,
                    chunk_index=chunk.chunk_index,
                    raptor_level=0,
                    embedding=embedding
                )
                self.db.add(db_chunk)

            await self.db.commit()
            print(f"[INGESTION] Chunks stored in database")

            # Create RAPTOR hierarchical summaries (skip if RAPTOR_LEVELS=0)
            if settings.raptor_levels > 0:
                print(f"[INGESTION] Creating RAPTOR summaries (levels={settings.raptor_levels})...")
                await self._create_raptor_summaries(book_id)
            else:
                print(f"[INGESTION] Skipping RAPTOR summaries (RAPTOR_LEVELS=0)")

            # Update status to extracting_framework
            book.processing_status = "extracting_framework"
            await self.db.commit()

        except Exception as e:
            print(f"[INGESTION] ERROR processing book {book_id}: {e}")
            import traceback
            traceback.print_exc()
            book.processing_status = "failed"
            await self.db.commit()
            raise e

    def _chunk_content(self, pages: list[dict]) -> list[TextChunk]:
        """Chunk pages into text chunks."""
        all_chunks = []
        chunk_index = 0

        for page in pages:
            content = page.get("content", "")
            if not content.strip():
                continue

            for chunk in self.chunker.chunk_text(
                text=content,
                page_number=page.get("page_number"),
                chapter_title=page.get("chapter_title")
            ):
                chunk.chunk_index = chunk_index
                all_chunks.append(chunk)
                chunk_index += 1

        return all_chunks

    async def _create_raptor_summaries(self, book_id: uuid.UUID) -> None:
        """
        Create RAPTOR hierarchical summaries.
        Level 0: Original chunks (already created)
        Level 1-3: Progressively higher-level summaries
        """
        print(f"[INGESTION] Creating RAPTOR summaries for book {book_id}...")
        from app.chains.raptor_summarizer import RaptorSummarizer

        summarizer = RaptorSummarizer()

        for level in range(1, settings.raptor_levels + 1):
            print(f"[INGESTION] RAPTOR level {level}: Getting chunks from level {level - 1}...")
            # Get chunks from previous level
            result = await self.db.execute(
                select(BookChunk)
                .where(
                    BookChunk.book_id == book_id,
                    BookChunk.raptor_level == level - 1
                )
                .order_by(BookChunk.chunk_index)
            )
            parent_chunks = list(result.scalars().all())
            print(f"[INGESTION] RAPTOR level {level}: Found {len(parent_chunks)} parent chunks")

            if len(parent_chunks) < 3:
                # Not enough chunks to summarize
                print(f"[INGESTION] RAPTOR level {level}: Not enough chunks, breaking")
                break

            # Create summaries using clustering
            print(f"[INGESTION] RAPTOR level {level}: Creating summaries...")
            summaries = await summarizer.create_level_summaries(
                chunks=parent_chunks,
                level=level
            )
            print(f"[INGESTION] RAPTOR level {level}: Created {len(summaries)} summaries")

            # Generate embeddings for summaries
            summary_texts = [s["content"] for s in summaries]
            embeddings = await self.embedding_service.embed_texts_batch(
                summary_texts,
                batch_size=50
            )

            # Store summary chunks
            for i, (summary, embedding) in enumerate(zip(summaries, embeddings)):
                db_chunk = BookChunk(
                    book_id=book_id,
                    content=summary["content"],
                    chapter_title=summary.get("chapter_title"),
                    chunk_index=i,
                    raptor_level=level,
                    parent_chunk_id=summary.get("parent_chunk_id"),
                    embedding=embedding
                )
                self.db.add(db_chunk)

            await self.db.commit()

    @staticmethod
    async def process_book_background(book_id: str, database_url: str) -> None:
        """
        Background task to process a book.
        Creates its own database session since it runs in a separate context.
        """
        print(f"[BACKGROUND] Starting background task for book {book_id}")
        from app.services.framework_service import FrameworkService

        engine = create_async_engine(database_url)
        async_session = async_sessionmaker(engine, expire_on_commit=False)

        async with async_session() as session:
            try:
                print(f"[BACKGROUND] Processing book {book_id}...")
                # Process book
                service = IngestionService(session)
                await service.process_book(uuid.UUID(book_id))

                # Extract framework
                print(f"[BACKGROUND] Extracting framework for book {book_id}...")
                framework_service = FrameworkService(session)
                await framework_service.extract_framework(uuid.UUID(book_id))
                print(f"[BACKGROUND] Framework extracted for book {book_id}")

                # Update status to completed
                result = await session.execute(
                    select(Book).where(Book.id == uuid.UUID(book_id))
                )
                book = result.scalar_one_or_none()
                if book:
                    book.processing_status = "completed"
                    await session.commit()
                    print(f"[BACKGROUND] Book {book_id} completed!")

            except Exception as e:
                print(f"[BACKGROUND] ERROR: {e}")
                import traceback
                traceback.print_exc()
                # Update status to failed
                result = await session.execute(
                    select(Book).where(Book.id == uuid.UUID(book_id))
                )
                book = result.scalar_one_or_none()
                if book:
                    book.processing_status = "failed"
                    await session.commit()
                raise e
            finally:
                await engine.dispose()
