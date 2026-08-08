"""Shared fixtures.

The fixed seed set is the basis of determinism verification in CI. Changing it
invalidates comparison against previously reported results.
"""

from __future__ import annotations

import pytest

FIXED_SEEDS = [4471, 1000, 1001, 1002, 90210]


@pytest.fixture(params=FIXED_SEEDS)
def seed(request: pytest.FixtureRequest) -> int:
    return request.param
