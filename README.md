# Socrates: AI Book Discussion Partner

Socrates is an AI-powered book discussion partner that enables genuine philosophical dialogue about books through Socratic questioning. Unlike typical RAG-based book Q&A systems that simply retrieve and summarize passages, Socrates extracts a deep intellectual framework from each book and uses it to engage in meaningful philosophical discussion.

## Key Features

- **Intellectual Framework Extraction**: Automatically extracts core thesis, key arguments, worldview assumptions, philosophical positions, internal tensions, and unique contributions from books
- **Socratic Dialogue**: AI discussion partner that pushes toward unstated assumptions rather than summarizing
- **RAPTOR Hierarchical Retrieval**: Multi-level text retrieval that provides both detailed passages and high-level synthesis
- **Conversation Branching**: Explore alternative discussion threads without losing context
- **Cross-Book Connections**: Find relationships between books in your library

## Architecture

Socrates implements a four-layer context stack:

1. **Structured Intellectual Framework** (pre-processed): Core thesis, arguments, heuristics, philosophical positions, worldview assumptions
2. **RAG Retrieval** (per query): Paragraph-level chunks with RAPTOR hierarchical summaries
3. **LLM Training Knowledge**: Cross-book connections, intellectual traditions
4. **Conversation History**: Previous discussion points, evolving threads

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.11+ / FastAPI / SQLAlchemy |
| Database | PostgreSQL + pgvector |
| LLM | OpenRouter API (Claude, GPT-4, etc.) |
| Frontend | Next.js 14 / React 18 / TypeScript |
| Book Parsing | PyMuPDF (PDF), ebooklib (EPUB) |
| Embeddings | OpenAI text-embedding-3-small |

## Quick Start

### Prerequisites

- Docker and Docker Compose
- OpenRouter API key

### Setup

1. Clone the repository:
```bash
git clone https://github.com/yourusername/socrates.git
cd socrates
```

2. Create environment file:
```bash
cp backend/.env.example backend/.env
# Edit backend/.env and add your OPENROUTER_API_KEY
```

3. Start the services:
```bash
docker-compose up -d
```

4. Access the application:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Local Development

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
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

## Usage

1. **Upload a Book**: Drag and drop a PDF or EPUB file on the home page
2. **Wait for Processing**: The system will:
   - Parse the book content
   - Create semantic chunks
   - Generate embeddings
   - Create RAPTOR hierarchical summaries
   - Extract the intellectual framework
3. **Start Discussing**: Click on a completed book to begin a Socratic dialogue
4. **Explore the Framework**: Switch to the Framework tab to see the extracted analysis
5. **Branch Conversations**: Click "Branch from here" on any assistant message to explore alternative discussion threads

## API Endpoints

### Books
- `POST /api/books/upload` - Upload a book
- `GET /api/books` - List all books
- `GET /api/books/{id}` - Get book details
- `GET /api/books/{id}/status` - Get processing status
- `GET /api/books/{id}/framework` - Get extracted framework

### Conversations
- `POST /api/conversations` - Create conversation
- `GET /api/conversations` - List conversations
- `GET /api/conversations/{id}` - Get conversation with branches
- `GET /api/conversations/{id}/messages` - Get messages
- `POST /api/conversations/{id}/branches` - Create branch

### Chat
- `POST /api/chat/{conversation_id}/message` - Send message
- `POST /api/chat/{conversation_id}/message/stream` - Send message (streaming)

## Configuration

Environment variables (in `backend/.env`):

```env
# Database
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/socrates

# OpenRouter
OPENROUTER_API_KEY=your_key_here
DEFAULT_MODEL=anthropic/claude-3.5-sonnet-20241022
FRAMEWORK_EXTRACTION_MODEL=anthropic/claude-3-opus-20240229
EMBEDDING_MODEL=openai/text-embedding-3-small

# Processing
CHUNK_SIZE=512
CHUNK_OVERLAP=50
RAPTOR_LEVELS=3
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
│   │   ├── chains/              # LLM chains
│   │   ├── parsers/             # Book parsers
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
└── docker-compose.yml
```

## License

MIT
