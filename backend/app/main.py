"""FastAPI application entry point for Socrates."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.api import books, conversations, chat

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan handler for startup and shutdown."""
    # Startup
    await init_db()
    yield
    # Shutdown (cleanup if needed)


app = FastAPI(
    title="Socrates",
    description="AI Book Discussion Partner - Engage in Socratic dialogue about books",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(books.router, prefix=f"{settings.api_prefix}/books", tags=["books"])
app.include_router(
    conversations.router,
    prefix=f"{settings.api_prefix}/conversations",
    tags=["conversations"]
)
app.include_router(chat.router, prefix=f"{settings.api_prefix}/chat", tags=["chat"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Socrates",
        "description": "AI Book Discussion Partner",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}
