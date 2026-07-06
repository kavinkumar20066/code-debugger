# =============================================================================
# backend/app/core/config.py
# =============================================================================
# Centralised settings management using Pydantic BaseSettings.
#
# HOW IT WORKS:
#   Pydantic reads values in this priority order:
#     1. Shell environment variables (highest priority)
#     2. Values in the .env file
#     3. Defaults defined here (lowest priority — safe fallbacks)
#
# WHY THIS PATTERN?
#   All configuration lives in one place. A missing required value raises
#   a clear error at startup, not buried inside a request handler.
# =============================================================================

from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    """
    Application-wide configuration.
    All fields map to environment variables (case-insensitive).
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",   # Silently ignore unknown env vars (Docker adds many)
    )

    # -------------------------------------------------------------------------
    # Application
    # -------------------------------------------------------------------------
    app_env: str = "development"
    app_debug: bool = True
    app_title: str = "AI Code Debugger & Analysis Portal"
    app_version: str = "1.0.0"
    allowed_origins: str = "http://localhost:5173,http://localhost:5174,http://localhost:5175"

    @property
    def cors_origins(self) -> List[str]:
        """Parse comma-separated ALLOWED_ORIGINS into a list."""
        return [origin.strip() for origin in self.allowed_origins.split(",")]

    # -------------------------------------------------------------------------
    # Database
    # -------------------------------------------------------------------------
    database_url: str

    # -------------------------------------------------------------------------
    # LLM Provider
    # -------------------------------------------------------------------------
    llm_provider: str = "gemini"              # "gemini", "openai", "huggingface", or "groq"
    llm_model_name: str = "gemini-1.5-flash"
    gemini_model_name: str = "gemini-1.5-flash"
    openai_model_name: str = "gpt-4o-mini"
    hf_model_name: str = "bigcode/starcoder"
    groq_model_name: str = "llama-3.3-70b-versatile"
    gemini_api_key: str = ""
    openai_api_key: str = ""
    hf_api_key: str = ""  # Hugging Face Inference API token (optional)
    groq_api_key: str = ""  # Groq API key (free tier available)

    # -------------------------------------------------------------------------
    # AI Mode
    # -------------------------------------------------------------------------
    ai_mode: str = "full"                     # "full" (includes fixed code) or "explanation" (plain English only)

    # -------------------------------------------------------------------------
    # Embeddings
    # -------------------------------------------------------------------------
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    embedding_dimension: int = 384   # MUST match pgvector column size

    # -------------------------------------------------------------------------
    # Vector Cache
    # -------------------------------------------------------------------------
    # Cosine similarity 0.0 (unrelated) to 1.0 (identical).
    # We use distance (1 - similarity), so:
    #   threshold = 0.95 → distance < 0.05 = cache hit
    similarity_threshold: float = 0.95

    # -------------------------------------------------------------------------
    # Code Execution Sandbox
    # -------------------------------------------------------------------------
    code_execution_timeout: int = 10   # Seconds before subprocess is killed


@lru_cache()
def get_settings() -> Settings:
    """
    Return a cached singleton Settings instance.

    @lru_cache ensures the .env file is only parsed ONCE per process — no
    repeated file I/O on every request.

    Usage in FastAPI:
        from app.core.config import get_settings
        settings = get_settings()
    """
    return Settings()
