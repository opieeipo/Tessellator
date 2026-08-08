# Ontologies

Generation rules for the overlay stage. Every rule traces to a published source;
rules without one are marked `source: unattributed` and reported as a study
limitation.

| Layer | Source | Role |
|---|---|---|
| Business process | Process taxonomy | Seeds capabilities per unit |
| Organization | W3C ORG vocabulary | Units, roles, reporting |
| Identity | SCIM core schema (RFC 7643) | Users, groups, entitlements |
| Controls | OSCAL, NIST SP 800-53 | Control implementation |

The active ontology version is pinned in `lockfile.json` and recorded in every
run manifest.
