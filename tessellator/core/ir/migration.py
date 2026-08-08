"""ESE-IR migrations.

Breaking changes bump the major version and ship a migration. Register each
migration under the version it upgrades *from*.
"""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from tessellator.core.ir.models import IR_VERSION

Migration = Callable[[dict[str, Any]], dict[str, Any]]

MIGRATIONS: dict[str, Migration] = {}


def migrate(document: dict[str, Any]) -> dict[str, Any]:
    """Upgrade a document to the current IR version, one hop at a time."""
    version = document.get("meta", {}).get("ir_version", IR_VERSION)
    while version != IR_VERSION:
        step = MIGRATIONS.get(version)
        if step is None:
            raise ValueError(f"no migration path from ESE-IR {version} to {IR_VERSION}")
        document = step(document)
        version = document["meta"]["ir_version"]
    return document
