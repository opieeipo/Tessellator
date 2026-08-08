"""Schema validation of ESE-IR documents against the published JSON Schema."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import jsonschema

from tessellator.config import settings
from tessellator.core.ir.models import IR_VERSION


def schema_path(version: str = IR_VERSION) -> Path:
    major = version.split(".")[0]
    return settings.schema_dir / "ese-ir" / f"v{major}" / "ese-ir.schema.json"


def load_schema(version: str = IR_VERSION) -> dict[str, Any]:
    return json.loads(schema_path(version).read_text())


def validate(document: dict[str, Any], version: str = IR_VERSION) -> list[str]:
    """Return a list of validation error messages; empty means valid."""
    validator = jsonschema.Draft202012Validator(load_schema(version))
    return [
        f"{'/'.join(str(p) for p in e.absolute_path) or '<root>'}: {e.message}"
        for e in validator.iter_errors(document)
    ]
