"""The GeneratorAdapter protocol.

All generator-specific knowledge lives behind an adapter. Adding a generator is
an adapter, not a change anywhere else — Larawan never sees a generator format.

Every adapter implements both `emit` and `ingest`, and a round trip through both
must be lossless for the fields ESE-IR declares. Verified in CI.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, Protocol, runtime_checkable

from tessellator.core.ir.models import ESEIRFragment, Section

Mode = Literal["plan", "deploy"]


@dataclass
class CoverageReport:
    """Which ESE-IR sections this adapter can emit and ingest.

    Losses must be declared. Undeclared loss fails the round-trip test.
    """

    emits: list[Section] = field(default_factory=list)
    ingests: list[Section] = field(default_factory=list)
    partial: dict[str, str] = field(default_factory=dict)
    known_losses: list[str] = field(default_factory=list)


@dataclass
class DeterminismReport:
    """Seeded generation support, known nondeterminism, mitigations.

    Surfaced in the manifest and on the Adapters screen. A red indicator here is
    the most important thing on that screen.
    """

    seeded: bool
    known_nondeterminism: list[str] = field(default_factory=list)
    mitigation: Literal["pass-seed", "wrap", "normalize-on-ingest", "pin-and-document"] | None = None
    notes: str | None = None


@dataclass
class GeneratorConfig:
    """A generator-native config file on disk, plus how it was produced."""

    adapter: str
    path: Path
    values: dict[str, Any] = field(default_factory=dict)


@dataclass
class ArtifactSet:
    """Whatever a generator produced: plan graphs, state, inventory, logs."""

    adapter: str
    root: Path
    files: list[Path] = field(default_factory=list)
    mode: Mode = "plan"


@runtime_checkable
class GeneratorAdapter(Protocol):
    name: str
    version_constraint: str

    def coverage(self) -> CoverageReport:
        """Which ESE-IR sections this adapter can emit and ingest."""
        ...

    def emit(self, fragment: ESEIRFragment, out: Path) -> GeneratorConfig:
        """ESE-IR fragment -> generator-native config."""
        ...

    def materialize(self, config: GeneratorConfig, mode: Mode) -> ArtifactSet:
        """Drive the generator. Plan-only unless deployment is explicitly requested."""
        ...

    def ingest(self, artifacts: ArtifactSet) -> ESEIRFragment:
        """Generator output -> ESE-IR fragment."""
        ...

    def is_deterministic(self) -> DeterminismReport:
        """Seeded generation support, known nondeterminism, mitigations."""
        ...

    def check(self) -> list[str]:
        """Missing external dependencies, reported at startup rather than mid-run."""
        ...
