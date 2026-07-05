from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "HireMind")
    environment: str = os.getenv("ENVIRONMENT", "development")
    max_upload_mb: int = int(os.getenv("MAX_UPLOAD_MB", "10"))
    temp_dir: str = os.getenv("TEMP_DIR", "")
    enable_llm: bool = os.getenv("ENABLE_LLM", "false").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }
    llm_provider: str = os.getenv("LLM_PROVIDER", "custom")
    llm_model: str = os.getenv("LLM_MODEL", "")

    @property
    def temp_path(self) -> Path:
        if self.temp_dir:
            return Path(self.temp_dir)
        return Path(os.getenv("TMPDIR", "/tmp"))


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

