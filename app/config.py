from __future__ import annotations

import os
import json
from datetime import datetime, timezone
from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


def parse_origins_str(origins: str | None) -> list[str]:
    if not origins:
        return []
    s = origins.strip()
    if s.startswith("["):
        try:
            data = json.loads(s)
            if isinstance(data, list):
                return [str(o).strip() for o in data if str(o).strip()]
        except json.JSONDecodeError:
            pass
    return [o.strip() for o in s.split(",") if o.strip()]


class Settings(BaseSettings):
    # Server
    HOST: str = Field(default="0.0.0.0")
    PORT: int = Field(default=8000)
    DEBUG: bool = Field(default=False)
    ENVIRONMENT: str = Field(default="production")

    # CORS (raw string from env; supports JSON list or comma-separated)
    ALLOWED_ORIGINS_RAW: str | None = Field(default=None)

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = Field(default=100)

    # File Upload
    MAX_FILE_SIZE_MB: int = Field(default=10)

    # Tesseract
    TESSERACT_CMD: str = Field(default="/usr/bin/tesseract")
    TESSERACT_LANG: str = Field(default="eng+hin")

    # Logging
    LOG_LEVEL: str = Field(default="INFO")
    LOG_DIR: str = Field(default="./logs")

    model_config = SettingsConfigDict(env_file=".env", env_prefix="", case_sensitive=False, extra="ignore")

    def now_iso(self) -> str:
        return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")

    # Backward-compatible accessor used throughout the app
    @property
    def ALLOWED_ORIGINS(self) -> list[str]:
        parsed = parse_origins_str(self.ALLOWED_ORIGINS_RAW)
        return parsed if parsed else ["http://localhost:3000"]


@lru_cache
def get_settings() -> Settings:
    # Support ALLOWED_ORIGINS as comma-separated when coming from env
    s = Settings()
    # Ensure log dir exists
    os.makedirs(s.LOG_DIR, exist_ok=True)
    return s
