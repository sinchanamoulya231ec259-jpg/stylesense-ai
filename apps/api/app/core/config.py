"""Application settings.

Single source of truth for environment configuration. Every other module
imports `settings` from here rather than reading `os.environ` directly, so
a missing or malformed variable fails loudly at process startup instead of
silently as `None` deep in a request handler.

Values are loaded from, in order of precedence: real environment variables,
then a `.env` file in this directory (see `.env.example` for the documented
list of variables and their purpose).
"""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Identity ----------------------------------------------------------
    environment: str = "development"
    """One of: development, test, production. Not yet branched on in
    Sprint 0 — reserved so later sprints have a single flag to check
    rather than inventing their own."""

    # Database ------------------------------------------------------------
    database_url: str = (
        "postgresql+asyncpg://stylesense:stylesense@localhost:5432/stylesense"
    )
    """Async SQLAlchemy connection string, used by the running app.
    Swapping to a Supabase connection string is a one-line change here."""

    @property
    def sync_database_url(self) -> str:
        """Sync variant (psycopg) for Alembic, which doesn't run async."""
        return self.database_url.replace("+asyncpg", "+psycopg")

    # CORS ------------------------------------------------------------
    cors_allowed_origins: list[str] = ["http://localhost:3000"]
    """Origins allowed to call this API from a browser. The Next.js dev
    server runs on :3000 by default."""

    # LLM -----------------------------------------------------------------
    openai_api_key: str | None = None
    """If unset, the AI parsing/rationale endpoints fall back to a
    deterministic rule-based path instead of failing — see
    app/integrations/llm/fallback.py. The product still works without a key."""
    openai_model: str = "gpt-4o-mini"


@lru_cache
def get_settings() -> Settings:
    """Cached settings instance.

    FastAPI dependency-injects this via `Depends(get_settings)` where
    needed, which makes settings overridable in tests without monkeypatching
    environment variables.
    """
    return Settings()


settings = get_settings()
