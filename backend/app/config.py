"""Centralised environment-based configuration for the BriefReady backend."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

from dotenv import load_dotenv
from pydantic import BaseModel, Field, SecretStr, field_validator

BACKEND_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BACKEND_DIR / ".env"

# Load local .env if present without overriding real environment variables.
load_dotenv(dotenv_path=ENV_FILE, override=False)

DEFAULT_CORS_ORIGINS: tuple[str, ...] = (
    "http://localhost:5173",
    "https://brief-ready-seven-kappa.vercel.app",
)
ALLOWED_CORS_METHODS: tuple[str, ...] = (
    "GET",
    "POST",
    "PUT",
    "PATCH",
    "DELETE",
    "OPTIONS",
)

# Current high-efficiency model listed on ai.google.dev/gemini-api/docs/models.
# Override via GEMINI_MODEL in backend/.env if targeting another active model.
DEFAULT_GEMINI_MODEL = "gemini-helium"
DEFAULT_GEMINI_TIMEOUT: float = 30.0
DEFAULT_GEMINI_MAX_RETRIES = 3


def parse_cors_origins(raw_origins: str | None) -> list[str]:
    """Parse a comma-separated CORS_ORIGINS value into a clean list of origins."""
    if not raw_origins or not raw_origins.strip():
        return list(DEFAULT_CORS_ORIGINS)

    origins = [origin.strip().rstrip("/") for origin in raw_origins.split(",") if origin.strip()]
    return origins or list(DEFAULT_CORS_ORIGINS)


def _parse_optional_secret(raw_value: str | None) -> SecretStr | None:
    """Wrap a non-empty environment secret in SecretStr to prevent accidental exposure."""
    if raw_value is None:
        return None
    stripped = raw_value.strip()
    if not stripped:
        return None
    return SecretStr(stripped)


class Settings(BaseModel):
    """Application settings loaded from environment variables."""

    app_name: str = "BriefReady"
    app_description: str = (
        "AI-Powered Requirements Engineering and Project Readiness Platform — "
        "Turn Vague Requests into Clear Project Briefs."
    )
    app_version: str = "0.1.0"
    app_env: Literal["development", "testing", "staging", "production"] = "development"
    app_host: str = "0.0.0.0"
    app_port: int = Field(default=8000, ge=1, le=65535)
    cors_origins: list[str] = Field(default_factory=lambda: list(DEFAULT_CORS_ORIGINS))
    cors_allow_credentials: bool = True

    # Google Gemini API configuration (never required for /health startup)
    gemini_api_key: SecretStr | None = None
    gemini_model: str = DEFAULT_GEMINI_MODEL
    gemini_timeout: float = Field(default=DEFAULT_GEMINI_TIMEOUT, gt=0, le=300)
    gemini_max_retries: int = Field(default=DEFAULT_GEMINI_MAX_RETRIES, ge=1, le=5)

    @field_validator("app_env", mode="before")
    @classmethod
    def normalize_app_env(cls, value: str) -> str:
        if isinstance(value, str):
            return value.strip().lower()
        return value

    @field_validator("gemini_model", mode="before")
    @classmethod
    def normalize_gemini_model(cls, value: str) -> str:
        if isinstance(value, str):
            stripped = value.strip()
            if not stripped:
                raise ValueError("GEMINI_MODEL must not be empty.")
            return stripped
        return value

    @field_validator("cors_origins")
    @classmethod
    def validate_cors_origins(cls, origins: list[str]) -> list[str]:
        if not origins:
            raise ValueError("CORS_ORIGINS must include at least one allowed origin.")
        if any(origin == "*" for origin in origins):
            raise ValueError(
                "Wildcard CORS origin '*' is not permitted. "
                "Specify explicit frontend origins in CORS_ORIGINS."
            )
        return origins

    @property
    def cors_middleware_kwargs(self) -> dict[str, object]:
        """Keyword arguments passed directly to FastAPI's CORSMiddleware."""
        return {
            "allow_origins": list(self.cors_origins),
            "allow_credentials": self.cors_allow_credentials,
            "allow_methods": list(ALLOWED_CORS_METHODS),
            "allow_headers": ["*"],
        }


def get_settings() -> Settings:
    """Build a Settings instance from the current process environment."""
    return Settings(
        app_env=os.getenv("APP_ENV", "development"),
        app_host=os.getenv("APP_HOST", "0.0.0.0"),
        app_port=int(os.getenv("APP_PORT", "8000")),
        cors_origins=parse_cors_origins(os.getenv("CORS_ORIGINS")),
        gemini_api_key=_parse_optional_secret(os.getenv("GEMINI_API_KEY")),
        gemini_model=os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL),
        gemini_timeout=float(os.getenv("GEMINI_TIMEOUT", str(DEFAULT_GEMINI_TIMEOUT))),
        gemini_max_retries=int(os.getenv("GEMINI_MAX_RETRIES", str(DEFAULT_GEMINI_MAX_RETRIES))),
    )
