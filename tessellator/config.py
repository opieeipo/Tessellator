"""Runtime configuration, loaded from the environment (see .env.example)."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

Mode = Literal["plan", "deploy"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TESSELLATOR_", env_file=".env", extra="ignore")

    output_dir: Path = Path("./out")
    ontology_dir: Path = Path("./ontologies")
    schema_dir: Path = Path("./schemas")
    adapters: str = "goad,purplecloud,native"
    default_baseline: str = "nist-800-53-rev5-moderate"
    materialize_mode: Mode = "plan"
    strict_determinism: bool = True
    fail_on_conflict: bool = True
    locale: str = "en"

    @property
    def enabled_adapters(self) -> list[str]:
        return [name.strip() for name in self.adapters.split(",") if name.strip()]


def ai_enabled() -> bool:
    """AI assistance sits at the edges only, and never on the ESE-IR path.

    Unprefixed because the setting is shared with Larawan.
    """
    return os.environ.get("AI_ENABLED", "false").lower() in {"1", "true", "yes"}


settings = Settings()
