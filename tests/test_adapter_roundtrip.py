"""Adapter round trip.

For each adapter, `emit` then `ingest` must return an ESE-IR fragment equivalent
to the input for all declared-covered fields. Lossy adapters must declare their
losses in `coverage()`; undeclared loss fails this test.
"""

from __future__ import annotations

import pytest

from tessellator.core.adapters import REGISTRY
from tessellator.core.adapters.base import GeneratorAdapter

ADAPTER_NAMES = sorted(REGISTRY)


@pytest.mark.parametrize("name", ADAPTER_NAMES)
def test_adapter_satisfies_protocol(name: str) -> None:
    assert isinstance(REGISTRY[name](), GeneratorAdapter)


@pytest.mark.parametrize("name", ADAPTER_NAMES)
def test_adapter_declares_coverage_and_determinism(name: str) -> None:
    adapter = REGISTRY[name]()
    coverage = adapter.coverage()
    assert coverage.emits or coverage.ingests
    report = adapter.is_deterministic()
    # A generator with known nondeterminism must name its mitigation.
    assert not report.known_nondeterminism or report.mitigation is not None


@pytest.mark.parametrize("name", ADAPTER_NAMES)
@pytest.mark.xfail(reason="adapters not implemented", strict=True)
def test_emit_then_ingest_is_lossless(name: str) -> None:
    raise NotImplementedError
