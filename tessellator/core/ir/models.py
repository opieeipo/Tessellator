"""ESE-IR models.

JSON is canonical. These models mirror `schemas/ese-ir/v1/ese-ir.schema.json`;
the schema is the contract with Larawan and the models must not drift from it
(enforced by tests/test_schema.py).

A superset, not an intersection: ESE-IR represents more than any single
generator emits. Adapters populate what they can and declare gaps in
`coverage()` rather than silently omitting.
"""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

IR_VERSION = "1.0.0"

Section = Literal[
    "organization",
    "capabilities",
    "applications",
    "infrastructure",
    "topology",
    "identity",
    "controls",
    "provenance",
    "entropy",
]


class Meta(BaseModel):
    ir_version: str = IR_VERSION
    seed: int
    config_hash: str
    ontology_version: str | None = None
    generator_versions: dict[str, str] = Field(default_factory=dict)


class ESEIRFragment(BaseModel):
    """The unit an adapter emits and ingests: a partial ESE-IR plus its origin."""

    produced_by: str
    sections: dict[str, Any] = Field(default_factory=dict)
    declared_gaps: list[str] = Field(default_factory=list)


class ESEIR(BaseModel):
    """A complete, reconciled Enterprise Synthetic Environment."""

    meta: Meta
    organization: dict[str, Any] = Field(default_factory=dict)
    capabilities: dict[str, Any] = Field(default_factory=dict)
    applications: dict[str, Any] = Field(default_factory=dict)
    infrastructure: dict[str, Any] = Field(default_factory=dict)
    topology: dict[str, Any] = Field(default_factory=lambda: {"nodes": [], "edges": []})
    identity: dict[str, Any] = Field(default_factory=dict)
    controls: dict[str, Any] = Field(default_factory=dict)
    provenance: dict[str, Any] = Field(default_factory=dict)
    entropy: dict[str, Any] = Field(default_factory=lambda: {"injections": []})
    attribution: dict[str, Any] = Field(default_factory=dict)
