"""Stage 8 — entropy: inject controlled irregularity.

A clean ontology-driven environment is too regular to be interesting, and worse,
it makes Larawan's job trivial. A model that learns six generation rules would appear
to reconstruct perfectly while having learned nothing about structure. This is
the single largest validity threat to the study.

Report the entropy configuration with any result: transferability at
`drift_rate = 0.0` is not comparable to transferability at `0.08`.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from tessellator.core.ir.models import ESEIR


@dataclass
class EntropyConfig:
    drift_rate: float = 0.08
    shadow_it_rate: float = 0.05
    legacy_rate: float = 0.06
    orphan_entitlement_rate: float = 0.10
    trust_anomaly_rate: float = 0.03
    documentation_lag: float = 0.12


@dataclass
class Injection:
    """Recorded in `entropy` with type and location. Ground truth."""

    kind: str
    location: str
    detail: dict[str, str] = field(default_factory=dict)


def inject(ese: ESEIR, config: EntropyConfig, seed: int) -> tuple[ESEIR, list[Injection]]:
    """Inject irregularity after reconciliation, recording every injection.

    Generator-native irregularity (GOAD's intentional AD weaknesses, for
    instance) is reported at ingest and accounted for separately, not
    double-counted here.
    """
    raise NotImplementedError
