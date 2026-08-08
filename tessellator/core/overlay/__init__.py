"""Stage 7 — overlay: attach ontology provenance to every asset.

The one thing Tessellator does that existing generators do not. A generator produces a
domain controller because you asked for one; Tessellator produces one because the
organization has an identity management capability, which exists because HR and
IT operations require it.

No asset appears in an ESE without either a chain to a business capability or an
explicit marker that it is injected entropy.
"""

from __future__ import annotations

from dataclasses import dataclass

from tessellator.core.ir.models import ESEIR

#: Every generation rule traces to a published source. Rules without one are
#: marked in the ontology and reported as a limitation.
ONTOLOGY_SOURCES = {
    "business_process": "Process taxonomy",
    "organization": "W3C ORG vocabulary",
    "identity": "SCIM core schema (RFC 7643)",
    "controls": "OSCAL, NIST SP 800-53",
}


@dataclass
class ProvenanceChain:
    """asset -> application -> capability -> unit."""

    asset_id: str
    application_id: str
    capability_id: str
    unit_id: str
    rule_source: str


def attach_provenance(ese: ESEIR, ontology_version: str) -> ESEIR:
    """Attach a provenance chain to every non-entropy asset."""
    raise NotImplementedError
