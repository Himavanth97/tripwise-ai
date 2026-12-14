from functools import lru_cache
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "TripWise AI"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"

    # Empty defaults to SQLite fallback
    DATABASE_URL: str = ""

    JWT_SECRET_KEY: str = "tripwise-dev-secret-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 24 * 7

    CORS_ORIGINS: str = "*"

    # LLM configuration (Gemini or OpenAI)
    LLM_PROVIDER: str = "auto"  # auto | gemini | openai
    LLM_API_KEY: str = ""
    GEMINI_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    LLM_MODEL: str = ""

    # External open-source API endpoints
    NOMINATIM_URL: str = "https://nominatim.openstreetmap.org"
    OVERPASS_URL: str = "https://overpass-api.de/api/interpreter"
    OSRM_URL: str = "https://router.project-osrm.org"
    EXTERNAL_HTTP_TIMEOUT: float = 8.0

    @property
    def cors_origin_list(self) -> List[str]:
        raw = self.CORS_ORIGINS.strip()
        if not raw or raw == "*":
            return ["*"]
        return [origin.strip() for origin in raw.split(",") if origin.strip()]

    @property
    def effective_database_url(self) -> str:
        url = (self.DATABASE_URL or "").strip()
        if not url:
            return "sqlite:///./tripwise.db"
        if url.startswith("mysql://"):
            url = url.replace("mysql://", "mysql+pymysql://", 1)
        return url

    @property
    def resolved_llm_key(self) -> str:
        return (self.LLM_API_KEY or self.GEMINI_API_KEY or self.OPENAI_API_KEY or "").strip()

    @property
    def resolved_llm_provider(self) -> str:
        if self.LLM_PROVIDER.lower() in {"gemini", "openai"}:
            return self.LLM_PROVIDER.lower()
        key = self.resolved_llm_key
        if key.startswith("AIza"):
            return "gemini"
        if key.startswith("sk-"):
            return "openai"
        if self.GEMINI_API_KEY:
            return "gemini"
        if self.OPENAI_API_KEY:
            return "openai"
        return "none"


@lru_cache
def get_settings() -> Settings:
    return Settings()
