"""Stage 2 — allocate: global address space, naming, trust boundaries, federation.

Independent generators each assume they own the world. Allocation happens here,
before any config is emitted, so fragments cannot collide.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Allocation:
    """The global decisions every adapter's config must respect."""

    cidr_by_slice: dict[str, str] = field(default_factory=dict)
    naming_policy: dict[str, str] = field(default_factory=dict)
    trust_boundaries: list[dict[str, str]] = field(default_factory=list)
    federation: list[dict[str, str]] = field(default_factory=list)


def allocate(plan: object, seed: int) -> Allocation:
    """Assign address space, names, boundaries, and federation trust."""
    raise NotImplementedError
