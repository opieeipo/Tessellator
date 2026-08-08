"""PurpleCloud adapter.

Azure and hybrid identity, Entra objects, domain-joined endpoints, SIEM
instrumentation. Terraform-generating by design, which makes ingest
straightforward: the plan graph carries the full resource set without
provisioning anything.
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


class PurpleCloudAdapter:
    name = "purplecloud"
    version_constraint = ">=1.0"

    def coverage(self) -> CoverageReport:
        return CoverageReport(
            emits=["infrastructure", "identity", "topology"],
            ingests=["infrastructure", "identity", "topology"],
            partial={"identity": "Entra objects and federation trust; no on-prem forest"},
        )

    def emit(self, fragment: ESEIRFragment, out: Path) -> GeneratorConfig:
        raise NotImplementedError

    def materialize(self, config: GeneratorConfig, mode: Mode) -> ArtifactSet:
        raise NotImplementedError

    def ingest(self, artifacts: ArtifactSet) -> ESEIRFragment:
        raise NotImplementedError

    def is_deterministic(self) -> DeterminismReport:
        return DeterminismReport(
            seeded=True,
            known_nondeterminism=["provider-assigned resource IDs in deploy mode"],
            mitigation="pass-seed",
            notes="Plan mode is deterministic given pinned provider versions in lockfile.json.",
        )

    def check(self) -> list[str]:
        raise NotImplementedError
