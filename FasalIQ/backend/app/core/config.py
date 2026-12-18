"""Application settings powered by Pydantic Settings."""

from functools import lru_cache
from pathlib import Path
from typing import List
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    """Environment-driven application configuration."""

    APP_NAME: str = "FasalIQ API"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api"

    # Security
    SECRET_KEY: str = "dev-only-insecure-secret-change-in-production-fasaliq-2026"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # Database
    DATABASE_URL: str = "sqlite:///./fasaliq_local.db"

    # CORS
    ALLOWED_ORIGINS: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Seed defaults (placeholders; override via environment variables)
    SEED_ADMIN_EMAIL: str = "admin@fasaliq.com"
    SEED_ADMIN_PASSWORD: str = "ChangeMeAdmin@123"
    SEED_FARMER_EMAIL: str = "farmer@fasaliq.com"
    SEED_FARMER_PASSWORD: str = "ChangeMeFarmer@123"

    # AGMARKNET optional API integration
    AGMARKNET_API_KEY: str = ""
    AGMARKNET_RESOURCE_ID: str = "9ef84268-d588-465a-a308-a864a43d0070"

    # Uploads and transparency labels
    MAX_UPLOAD_SIZE_MB: int = 5
    DATA_SOURCE_LABEL: str = "SAMPLE_DEMO_DATA"
    MODEL_DIR: Path = BACKEND_DIR / "trained_models"
    DATASETS_DIR: Path = BACKEND_DIR / "datasets"

    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    @property
    def normalized_database_url(self) -> str:
        """Normalize legacy postgres:// URLs from hosting providers for SQLAlchemy."""
        url = self.DATABASE_URL.strip()
        if url.startswith("postgres://"):
            url = "postgresql://" + url[len("postgres://") :]
        return url

    @property
    def cors_origins(self) -> List[str]:
        """Parse comma-separated CORS origins cleanly."""
        origins = [
            origin.strip().rstrip("/")
            for origin in self.ALLOWED_ORIGINS.split(",")
            if origin.strip()
        ]
        return origins or ["http://localhost:5173"]

    @property
    def is_production(self) -> bool:
        return self.ENVIRONMENT.lower() == "production"


@lru_cache()
def get_settings() -> Settings:
    """Cached settings singleton."""
    return Settings()


settings = get_settings()
