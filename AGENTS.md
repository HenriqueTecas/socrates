# Socrates: AI Book Discussion Partner

## Project Overview

Socrates is an AI-powered book discussion partner that enables genuine philosophical dialogue about books through Socratic questioning. Unlike typical RAG-based book Q&A systems that simply retrieve and summarize passages, Socrates extracts a deep intellectual framework from each book and uses it to engage in meaningful philosophical discussion.

## Architecture

### Four-Layer Context Stack

1. **Structured Intellectual Framework** (pre-processed): Core thesis, arguments, heuristics, philosophical positions, worldview assumptions
2. **RAG Retrieval** (per query): Paragraph-level chunks with optional RAPTOR hierarchical summaries
3. **LLM Training Knowledge**: Cross-book connections, intellectual traditions
4. **Conversation History**: Previous discussion points, evolving threads

### Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.11+ / FastAPI / SQLAlchemy |
| Database | PostgreSQL + pgvector |
| LLM | OpenRouter API (Claude, GPT-4, etc.) |
| Frontend | Next.js 14 / React 18 / TypeScript |
| Book Parsing | PyMuPDF (PDF), ebooklib (EPUB) |
| Embeddings | sentence-transformers (local, no API key needed) |

## Quick Start

### Prerequisites

- Docker and Docker Compose
- OpenRouter API key (get free at https://openrouter.ai/keys)

### Setup

1. Clone and navigate to the repository:
```bash
cd socrates
```

2. Configure environment:
```bash
cp backend/.env.example backend/.env
# Edit backend/.env and add your OPENROUTER_API_KEY
```

3. Start services:
```bash
docker-compose up -d
```

4. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Configuration

### Environment Variables (backend/.env)

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/socrates

# OpenRouter (for LLM calls)
OPENROUTER_API_KEY=your_key_here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
DEFAULT_MODEL=moonshotai/kimi-k2.5
FRAMEWORK_EXTRACTION_MODEL=moonshotai/kimi-k2.5

# Processing
CHUNK_SIZE=512
CHUNK_OVERLAP=50
RAPTOR_LEVELS=0  # Set to 0 to skip RAPTOR, 1-3 for hierarchical summaries

# Storage
UPLOAD_DIR=/app/uploads
```

### RAPTOR Configuration

**RAPTOR** (Recursive Abstractive Processing for Tree-Organized Retrieval) creates hierarchical summaries:

- `RAPTOR_LEVELS=0`: Skip RAPTOR entirely (fastest, ~1-2 min processing)
- `RAPTOR_LEVELS=1`: One summary level (~5 min, ~10 API calls)
- `RAPTOR_LEVELS=3`: Full hierarchy (slowest, ~10-30 min, ~40-60 API calls)

**Recommendation**: Use `RAPTOR_LEVELS=0` for testing or cost-conscious usage. The raw chunks with embeddings provide good retrieval quality.

## Development

### Local Development (without Docker)

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

**Database:**
```bash
docker-compose up -d db
```

## Project Structure

```
socrates/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Settings
│   │   ├── database.py          # SQLAlchemy setup
│   │   ├── models/              # Database models
│   │   ├── schemas/             # Pydantic schemas
│   │   ├── api/                 # API routes
│   │   ├── services/            # Business logic
│   │   ├── chains/              # LLM chains (RAPTOR, framework extraction, chat)
│   │   ├── parsers/             # Book parsers (PDF, EPUB)
│   │   └── utils/               # Utilities
│   ├── alembic/                 # Database migrations
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── app/                 # Next.js pages
│   │   ├── components/          # React components
│   │   ├── hooks/               # Custom hooks
│   │   └── lib/                 # Utilities & types
│   └── package.json
├── docker-compose.yml
└── README.md
```

## API Endpoints

### Books
- `POST /api/books/upload` - Upload a book (PDF/EPUB)
- `GET /api/books` - List all books
- `GET /api/books/{id}` - Get book details
- `GET /api/books/{id}/framework` - Get extracted framework

### Conversations
- `POST /api/conversations` - Create conversation
- `GET /api/conversations` - List conversations
- `GET /api/conversations/{id}` - Get conversation with branches

### Chat
- `POST /api/chat/{conversation_id}/message` - Send message
- `POST /api/chat/{conversation_id}/message/stream` - Send message (streaming)

## Common Issues

### Processing Stuck on "Processing"
- Check `docker-compose logs backend` for errors
- Verify OpenRouter API key is valid
- Set `RAPTOR_LEVELS=0` for faster processing

### Database Connection Errors
- Ensure Docker container `socrates-db` is running
- Check `DATABASE_URL` in backend/.env

### Vector Search Errors
- Ensure pgvector extension is enabled in PostgreSQL
- Verify embedding dimensions match (384 for all-MiniLM-L6-v2)

## License

MIT
