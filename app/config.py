from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_env: str
    aws_region: str
    port: int
    log_level: str
    ready: bool

    @classmethod
    def from_env(cls) -> Settings:
        return cls(
            app_env=os.getenv("APP_ENV", "local"),
            aws_region=os.getenv("AWS_REGION", "eu-south-1"),
            port=int(os.getenv("PORT", "8088")),
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            ready=os.getenv("APP_READY", "true").lower() in ("1", "true", "yes"),
        )