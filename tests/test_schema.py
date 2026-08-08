"""ESE-IR schema validation, and that the models have not drifted from it."""

from __future__ import annotations

from tessellator.core.determinism import content_hash
from tessellator.core.ir.models import ESEIR, Meta
from tessellator.core.ir.validation import load_schema, validate


def empty_ese(seed: int) -> ESEIR:
    return ESEIR(meta=Meta(seed=seed, config_hash=content_hash({"seed": seed})))


def test_empty_ese_validates(seed: int) -> None:
    assert validate(empty_ese(seed).model_dump(mode="json")) == []


def test_models_cover_every_schema_section() -> None:
    """The schema is the contract with Larawan; the models must not drift from it."""
    required = set(load_schema()["required"])
    assert required <= set(ESEIR.model_fields)


def test_missing_section_is_rejected(seed: int) -> None:
    document = empty_ese(seed).model_dump(mode="json")
    del document["provenance"]
    assert validate(document) != []
