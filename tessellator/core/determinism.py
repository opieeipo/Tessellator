"""Seeded RNG and hash verification.

Tessellator's own stages (allocate, reconcile, overlay, entropy) are fully deterministic
under a single seeded RNG. Only materialization is delegated, and only
materialization needs the per-adapter determinism machinery in `adapters.base`.
"""

from __future__ import annotations

import hashlib
import json
import random
from typing import Any


class SeededRNG:
    """The single source of randomness for Tessellator's own stages.

    Derive a named child stream per stage so adding a stage cannot shift the
    draw sequence of the stages before it.
    """

    def __init__(self, seed: int) -> None:
        self.seed = seed
        self._root = random.Random(seed)

    def stream(self, name: str) -> random.Random:
        """A stable, independent RNG stream for `name`."""
        digest = hashlib.sha256(f"{self.seed}:{name}".encode()).digest()
        return random.Random(int.from_bytes(digest[:8], "big"))


def stable_id(seed: int, path: str, index: int) -> str:
    """An ESE-IR identifier derived deterministically from seed, path, and index.

    Generator-native identifiers are retained in `attribution` but never used as
    keys; these are what survive a round trip.
    """
    digest = hashlib.sha256(f"{seed}:{path}:{index}".encode()).hexdigest()
    return f"{path.replace('/', '-')}-{digest[:12]}"


def content_hash(payload: Any) -> str:
    """Canonical hash of a JSON-serializable payload, for config and run hashes."""
    canonical = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode()).hexdigest()
