"""Stage 6 — reconcile: stitch fragments, resolve conflicts, verify integrity.

Overlapping claims are resolved by a declared precedence order and every
resolution is logged. Unresolvable conflicts fail the run rather than silently
producing an inconsistent ESE.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from tessellator.core.ir.models import ESEIR, ESEIRFragment


class ReconciliationError(Exception):
    """An unresolvable conflict. Fails the run by design."""


@dataclass
class Conflict:
    path: str
    claimants: list[str]
    resolution: str | None = None


@dataclass
class IntegrityResult:
    """Post-reconciliation assertions."""

    passed: bool
    failures: list[str] = field(default_factory=list)


def reconcile(fragments: list[ESEIRFragment], seed: int) -> tuple[ESEIR, list[Conflict]]:
    """Stitch fragments into one ESE-IR, logging every conflict resolution."""
    raise NotImplementedError


def check_integrity(ese: ESEIR) -> IntegrityResult:
    """Every entitlement references an existing identity, every trust edge
    references existing endpoints, the topology graph is connected, and every
    non-entropy asset has a provenance chain."""
    raise NotImplementedError
