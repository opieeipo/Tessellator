"""Determinism verification — the single most important test in the repository.

Fixed seeds regenerated and diffed in CI. Any adapter that cannot pass this is
not usable for the study and should be dropped rather than worked around.
"""

from __future__ import annotations

import pytest

from tessellator.core.determinism import SeededRNG, content_hash, stable_id


def test_streams_are_reproducible(seed: int) -> None:
    a = SeededRNG(seed).stream("entropy").random()
    b = SeededRNG(seed).stream("entropy").random()
    assert a == b


def test_streams_are_independent(seed: int) -> None:
    rng = SeededRNG(seed)
    assert rng.stream("entropy").random() != rng.stream("allocate").random()


def test_stable_ids_derive_from_seed_path_index(seed: int) -> None:
    assert stable_id(seed, "identity/users", 3) == stable_id(seed, "identity/users", 3)
    assert stable_id(seed, "identity/users", 3) != stable_id(seed + 1, "identity/users", 3)


def test_content_hash_is_key_order_independent() -> None:
    assert content_hash({"a": 1, "b": 2}) == content_hash({"b": 2, "a": 1})


@pytest.mark.xfail(reason="build pipeline not implemented", strict=True)
def test_full_run_regenerates_identically(seed: int) -> None:
    """`tessellator verify`: regenerate a run and diff the resulting ESE-IR."""
    raise NotImplementedError
