"""GOAD adapter.

Active Directory forests, domains, trusts, users, groups, ACL structure, and
intentional misconfiguration. GOAD ships its own AD weaknesses; `ingest` reports
them separately so Tessellator does not double-count them against injected entropy —
generator-native irregularity is fixed across runs, Tessellator-injected irregularity is
what varies with the entropy configuration.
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


class GOADAdapter:
    name = "goad"
    version_constraint = ">=3.0"

    def coverage(self) -> CoverageReport:
        return CoverageReport(
            emits=["identity", "topology", "infrastructure"],
            ingests=["identity", "topology", "infrastructure"],
            partial={
                "topology": "AD trust edges only; no cloud or WAN segments",
                "infrastructure": "domain-joined hosts only",
            },
        )

    def emit(self, fragment: ESEIRFragment, out: Path) -> GeneratorConfig:
        raise NotImplementedError

    def materialize(self, config: GeneratorConfig, mode: Mode) -> ArtifactSet:
        raise NotImplementedError

    def ingest(self, artifacts: ArtifactSet) -> ESEIRFragment:
        raise NotImplementedError

    def is_deterministic(self) -> DeterminismReport:
        return DeterminismReport(
            seeded=False,
            known_nondeterminism=["object GUIDs", "SIDs", "provisioning timestamps"],
            mitigation="normalize-on-ingest",
            notes="Unstable identity fields are canonicalized during ingest; "
            "native values retained in attribution.",
        )

    def check(self) -> list[str]:
        raise NotImplementedError
