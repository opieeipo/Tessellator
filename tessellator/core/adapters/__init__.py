"""Adapter registry.

Adapters are resolved by name from `TESSELLATOR_ADAPTERS`. Dependencies are checked at
startup rather than failing mid-run.
"""

from __future__ import annotations

from tessellator.config import settings
from tessellator.core.adapters.base import GeneratorAdapter
from tessellator.core.adapters.goad.adapter import GOADAdapter
from tessellator.core.adapters.native.adapter import NativeAdapter
from tessellator.core.adapters.purplecloud.adapter import PurpleCloudAdapter

REGISTRY: dict[str, type[GeneratorAdapter]] = {
    "goad": GOADAdapter,
    "purplecloud": PurpleCloudAdapter,
    "native": NativeAdapter,
}


def load_enabled() -> list[GeneratorAdapter]:
    """Instantiate the adapters named in TESSELLATOR_ADAPTERS, in declared order."""
    missing = [n for n in settings.enabled_adapters if n not in REGISTRY]
    if missing:
        raise ValueError(f"unknown adapter(s): {', '.join(missing)}")
    return [REGISTRY[name]() for name in settings.enabled_adapters]


__all__ = ["REGISTRY", "GeneratorAdapter", "load_enabled"]
