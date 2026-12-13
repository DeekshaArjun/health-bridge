"""Application configuration loaded from server/.env and environment variables."""

import os
from pathlib import Path

from dotenv import load_dotenv

SERVER_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(SERVER_ROOT / ".env")


def _parse_origins(raw_origins: str) -> list[str]:
    """Split comma-separated CORS origins and strip whitespace."""
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]


class Config:
    """Base Flask configuration for HealthBridge AI."""

    APP_ENV = os.getenv("APP_ENV", os.getenv("FLASK_ENV", "development"))
    PORT = int(os.getenv("PORT", "5000"))
    CORS_ORIGINS = _parse_origins(os.getenv("CORS_ORIGINS", "http://localhost:5173"))

    # Supabase backend configuration (service-role & JWT secret stay strictly server-side)
    SUPABASE_URL = os.getenv("SUPABASE_URL", "")
    SUPABASE_SERVICE_ROLE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY", "")
    SUPABASE_JWT_SECRET = os.getenv("SUPABASE_JWT_SECRET", "")

    # Optional server-side LLM settings (never exposed in responses)
    LLM_API_KEY = os.getenv("LLM_API_KEY", "")
    LLM_MODEL = os.getenv("LLM_MODEL", "")
