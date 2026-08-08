"""Tessellator-native emission.

OSCAL system security plans and component definitions, rendered with Jinja
templates over the reconciled ESE-IR. Marked `attribution: tessellator-native` so its
provenance stays distinguishable from delegated output.

Fully deterministic: this is Tessellator's own code, not a delegated generator.
"""

from __future__ import annotations

from pathlib import Path

from tessellator.core.adapters.base import (
    ArtifactSet,
    CoverageReport,
    DeterminismReport,
    GeneratorConfig,
    Mode,
)
from tessellator.core.ir.models import ESEIRFragment

ATTRIBUTION = "tessellator-native"
TEMPLATE_DIR = Path(__file__).parent / "templates"


class NativeAdapter:
    name = "native"
    version_constraint = "*"

    def coverage(self) -> CoverageReport:
        return CoverageReport(emits=["controls"], ingests=["controls"])

    def emit(self, fragment: ESEIRFragment, out: Path) -> GeneratorConfig:
        raise NotImplementedError

    def materialize(self, config: GeneratorConfig, mode: Mode) -> ArtifactSet:
        raise NotImplementedError

    def ingest(self, artifacts: ArtifactSet) -> ESEIRFragment:
        raise NotImplementedError

    def is_deterministic(self) -> DeterminismReport:
        return DeterminismReport(seeded=True, mitigation="pass-seed")

    def check(self) -> list[str]:
        return []
