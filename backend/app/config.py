"""
Application configuration — pydantic-settings reads from environment variables
and an optional .env file.  All sensitive values come ONLY from env vars, never
from source code.
"""
from __future__ import annotations

import base64
import json
import os
from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Anthropic ──────────────────────────────────────────────────────────────
    anthropic_api_key: str
    claude_model: str = "claude-3-5-sonnet-20241022"
    agent_max_iterations: int = 5
    agent_timeout_seconds: int = 30

    # ── WhatsApp Cloud API ─────────────────────────────────────────────────────
    whatsapp_verify_token: str
    whatsapp_app_secret: str  # used for HMAC-SHA256 webhook signature validation

    # ── Firebase ───────────────────────────────────────────────────────────────
    firebase_project_id: str = "aifbar"
    # Exactly one of these must be set:
    firebase_service_account_path: str | None = None
    firebase_service_account_b64: str | None = None  # base64-encoded JSON (Cloud Run)

    # ── App ────────────────────────────────────────────────────────────────────
    environment: Literal["development", "production"] = "development"
    log_level: str = "INFO"
    allowed_origins: str = "http://localhost:5173"

    # ── Rate limiting ──────────────────────────────────────────────────────────
    rate_limit_per_minute: int = 20

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def allowed_origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",")]

    def get_firebase_credentials_dict(self) -> dict:
        """Return the Firebase service account as a dict, regardless of how
        the credentials were supplied (file path or base64 env var)."""
        if self.firebase_service_account_b64:
            raw = base64.b64decode(self.firebase_service_account_b64)
            return json.loads(raw)
        if self.firebase_service_account_path:
            with open(self.firebase_service_account_path) as f:
                return json.load(f)
        raise RuntimeError(
            "No Firebase credentials provided. Set FIREBASE_SERVICE_ACCOUNT_PATH "
            "or FIREBASE_SERVICE_ACCOUNT_B64."
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Cached singleton — safe to call anywhere without re-reading env vars."""
    return Settings()


# Convenience alias used by FastAPI Depends()
settings = get_settings()
