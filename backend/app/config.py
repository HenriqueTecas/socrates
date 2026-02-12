"""Application configuration using pydantic-settings."""

from functools import lru_cache
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )

    # Database
    database_url: str = "postgresql+asyncpg://postgres:password@localhost:5432/socrates"

    # OpenRouter (for LLM)
    openrouter_api_key: str = ""
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    default_model: str = "anthropic/claude-3.5-sonnet-20241022"
    framework_extraction_model: str = "anthropic/claude-3-opus-20240229"

    # OpenAI (for embeddings) - OpenRouter doesn't support embeddings API
    openai_api_key: str = ""  # Set this to your OpenAI API key for embeddings
    openai_base_url: str = "https://api.openai.com/v1"
    embedding_model: str = "text-embedding-3-small"

    # Processing
    chunk_size: int = 512
    chunk_overlap: int = 50
    raptor_levels: int = 3

    # Storage
    upload_dir: Path = Path("./uploads")

    # API
    api_prefix: str = "/api"
    debug: bool = False

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.upload_dir.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
