"""Application configuration via environment variables."""
import os
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


BASE_DIR = Path(__file__).resolve().parent.parent  # backend/
REPO_ROOT = BASE_DIR.parent
DATA_DIR = Path(os.environ.get("DATA_DIR", str(REPO_ROOT / "data")))


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(REPO_ROOT / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Fleet Intelligence API"
    app_version: str = "0.1.0"
    app_env: str = "development"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    rate_limit_per_minute: int = 120
    agent_rate_limit_per_minute: int = 30

    # Database: SQLite default fallback; PostgreSQL+pgvector supported via env var
    database_url: str = f"sqlite:///{(DATA_DIR / 'fleet_intelligence.db').as_posix()}"

    # Intelligence Layer
    llm_provider: str = "gemini"
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.5-flash"
    gemini_daily_limit: int = 150
    gemini_timeout_seconds: float = 18.0
    gemini_max_input_chars: int = 8000
    embedding_provider: str = "local_tfidf_svd"
    embedding_model: str = "BAAI/bge-small-en-v1.5"

    # Reproducibility
    random_seed: int = 20250901

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_gemini_configured(self) -> bool:
        return bool(self.gemini_api_key and len(self.gemini_api_key.strip()) > 10)


settings = Settings()
