"""Stage 1 — plan: decide which slices exist and which generator owns each."""

from __future__ import annotations

from dataclasses import dataclass, field

from tessellator.core.ir.models import Section


@dataclass
class Slice:
    """One piece of the environment and the adapter responsible for it."""

    name: str
    sections: list[Section]
    adapter: str


@dataclass
class BuildPlan:
    seed: int
    slices: list[Slice] = field(default_factory=list)
    unowned_sections: list[Section] = field(default_factory=list)


def plan_slices(seed: int, size: str, vertical: str) -> BuildPlan:
    """Select slices and assign an owning adapter to each."""
    raise NotImplementedError
