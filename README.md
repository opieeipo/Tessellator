# Tessellator: Enterprise Synthetic Environment Orchestrator

**Composes existing environment generators into a coherent enterprise. Owns the canonical representation. Contains no machine learning by design.**

The open source security community has built good deterministic environment generators, but each owns a slice: GOAD covers Active Directory, PurpleCloud covers Azure and hybrid identity, CNAPPgoat and XMGoat cover cloud-native infrastructure. None spans an enterprise, because none was built to. Composing them by hand is possible and tedious, and the result is not reproducible.

Tessellator is the layer above them. It takes a single specification, drives the underlying generators to materialize their respective slices, reconciles the results into one addressed and federated environment, and emits everything as a versioned intermediate representation.

That representation, **ESE-IR**, is the contract with [Larawan](https://github.com/opieeipo/Larawan). Tessellator is the only component that knows what a generator config file looks like. Larawan never sees one.

If you are looking for the research contribution, it is in Larawan. Tessellator is plumbing plus one idea: an ontology overlay that gives every asset a traceable business justification.

---

## Table of contents

- [Terminology](#terminology)
- [What Tessellator actually does](#what-tessellator-actually-does)
- [Design constraints](#design-constraints)
- [The ESE-IR format](#the-ese-ir-format)
- [Adapters](#adapters)
- [The ontology overlay](#the-ontology-overlay)
- [Entropy and realism](#entropy-and-realism)
- [Reconciliation](#reconciliation)
- [Determinism under delegation](#determinism-under-delegation)
- [Architecture](#architecture)
- [Web interface](#web-interface)
- [Design system](#design-system)
- [Optional AI assistance](#optional-ai-assistance)
- [Installation](#installation)
- [Configuration](#configuration)
- [CLI usage](#cli-usage)
- [Testing](#testing)
- [Scope](#scope)
- [Prior art and attribution](#prior-art-and-attribution)
- [License and citation](#license-and-citation)

---

## Terminology

**Enterprise Synthetic Environment (ESE).** A complete, internally consistent, organization-scale technology ecosystem spanning business function, application, infrastructure, identity, and control layers. Distinguished from a cyber range or lab, which is typically a handful of hosts on one subnet built to exercise a specific technique.

**ESE-IR.** The canonical JSON representation of an ESE. Versioned, schema-validated, generator-agnostic. The only format Larawan consumes or produces.

**Generator.** An existing open source tool that materializes some slice of an environment. GOAD, PurpleCloud, and similar.

**Adapter.** Tessellator code translating between ESE-IR and one generator, in both directions.

**Tessellator.** This component, the orchestrator, formerly designated G1.

**Larawan.** The synthesis component, formerly designated G2, at [github.com/opieeipo/Larawan](https://github.com/opieeipo/Larawan). It consumes a reference ESE-IR and produces a synthetic one, and it is where the research contribution lives. Tessellator and Larawan meet only at ESE-IR.

**Larawan-A / Larawan-B.** Larawan's two outputs: the mapping key that never leaves the organizational boundary, and the shareable synthetic ESE-IR that Tessellator materializes. Defined in [Larawan's README](https://github.com/opieeipo/Larawan#the-two-outputs).

**G3.** The third stage of the study pipeline, materializing a synthesized ESE-IR. Not a separate codebase — it is Tessellator with a different input, and so it has no name of its own.

---

## What Tessellator actually does

```
  ontology + seed + config
            |
            v
  [1] plan          decide which slices exist and which generator owns each
            |
            v
  [2] allocate      global address space, naming, trust boundaries, federation
            |
            v
  [3] emit configs  ESE-IR fragment -> generator-native config, per adapter
            |
            v
  [4] materialize   drive each generator (plan-only by default)
            |
            v
  [5] ingest        generator output -> ESE-IR fragment, per adapter
            |
            v
  [6] reconcile     stitch fragments, resolve conflicts, verify integrity
            |
            v
  [7] overlay       attach ontology provenance to every asset
            |
            v
  [8] entropy       inject controlled irregularity
            |
            v
  [9] serialize     ESE-IR + ground truth manifest
```

Stage 4 runs generators in plan-only mode unless deployment is explicitly requested. A Terraform plan carries the full resource graph without provisioning anything, which means an ESE can be produced and analyzed at zero cloud cost.

**G3 is Tessellator.** Materializing a synthesized ESE-IR from Larawan is stages 3 through 9 with a different input. Same adapters, same reconciliation, same emitters. This is the property that lets the study attribute any reference-versus-synthetic difference to the specification rather than to generator implementation, and it is the main reason the adapters are bidirectional.

---

## Design constraints

**No learned components anywhere in the path.** Introducing a model into Tessellator would confound the study, since differences between reference and synthetic environments could then originate on either side.

**Adapters are bidirectional and symmetric.** Every adapter implements both `emit` and `ingest`, and a round trip through both must be lossless for the fields ESE-IR declares. Verified in CI.

**Larawan never sees a generator format.** All generator-specific knowledge lives behind an adapter. Adding a generator is an adapter, not a change anywhere else.

**Every asset carries provenance.** No asset appears in an ESE without either a chain to a business capability or an explicit marker that it is injected entropy. This is what allows outcomes to be reported in business terms.

---

## The ESE-IR format

JSON, validated against a published JSON Schema, versioned with explicit migration paths. XML emission is available for OSCAL interoperability but JSON is canonical.

```
ese-ir/
  meta                 version, seed, config hash, ontology version, generator versions
  organization         units, roles, reporting structure
  capabilities         business processes, unit assignment
  applications         services, data classification, dependencies
  infrastructure       compute, storage, network, cloud resources
  topology             nodes, edges, trust relationships, segmentation
  identity             users, groups, entitlements (SCIM core schema)
  controls             control implementation statements (OSCAL)
  provenance           asset to application to capability to unit chains
  entropy              injected irregularities, typed and located
  attribution          which generator produced which fragment
```

Design notes.

**Superset, not intersection.** ESE-IR represents more than any single generator emits. Adapters populate what they can and declare gaps rather than silently omitting. Coverage per adapter is reported in the manifest.

**Stable identifiers.** Every element carries an ESE-IR identifier derived deterministically from seed, path, and index. Generator-native identifiers are retained in `attribution` but never used as keys. This is what makes Larawan-A mapping meaningful and what survives round-tripping.

**Graph as first-class.** Topology is a node-link structure, not implied by resource nesting. Larawan's graph model consumes it directly.

**`entropy` and `provenance` are ground truth.** They exist so the study can ask not just whether structure survived synthesis, but whether the specific rare structures that findings depend on survived. Both are excluded from anything crossing an organizational boundary.

Schema lives in `schemas/ese-ir/v1/`. Breaking changes bump the major version and ship a migration.

---

## Adapters

```python
class GeneratorAdapter(Protocol):
    name: str
    version_constraint: str

    def coverage(self) -> CoverageReport:
        """Which ESE-IR sections this adapter can emit and ingest."""

    def emit(self, fragment: ESEIRFragment, out: Path) -> GeneratorConfig: ...

    def materialize(self, config: GeneratorConfig, mode: Mode) -> ArtifactSet: ...

    def ingest(self, artifacts: ArtifactSet) -> ESEIRFragment: ...

    def is_deterministic(self) -> DeterminismReport:
        """Seeded generation support, known nondeterminism, mitigations."""
```

### Shipped

**GOAD adapter.** Active Directory forests, domains, trusts, users, groups, ACL structure, intentional misconfiguration. Covers `identity`, part of `topology`, part of `infrastructure`.

**PurpleCloud adapter.** Azure and hybrid identity, Entra objects, domain-joined endpoints, SIEM instrumentation. Terraform-generating by design, which makes ingest straightforward. Covers `infrastructure`, `identity`, `topology`.

Two adapters, deliberately. Enough to demonstrate that composition works across the on-prem-to-cloud boundary, which is where the interesting trust relationships live. More generators is integration work, not research.

### Planned

CNAPPgoat and XMGoat for cloud-native, Ludus for general virtualization, Splunk Attack Range for telemetry. Listed as future work.

### Direct emission

For the parts no generator covers, mainly the control layer, Tessellator emits directly: OSCAL system security plans and component definitions via Jinja templates over the reconciled ESE-IR. Marked as `attribution: tessellator-native` so its provenance is distinguishable from delegated output.

---

## The ontology overlay

This is the one thing Tessellator does that existing generators do not.

A cyber range generator produces a domain controller because you asked for a domain controller. Tessellator produces one because the organization has an identity management capability, which exists because HR and IT operations require it, which exists because the organization has employees.

Overlay sources:

| Layer | Source | Role |
|---|---|---|
| Business process | Process taxonomy | Seeds capabilities per unit |
| Organization | W3C ORG vocabulary | Units, roles, reporting |
| Identity | SCIM core schema (RFC 7643) | Users, groups, entitlements |
| Controls | OSCAL, NIST SP 800-53 | Control implementation |

Every generation rule traces to a published source. Rules without one are marked in the ontology and reported as a limitation.

The payoff appears in analysis: a finding lands on the general ledger and the payroll system, not on host `10.4.2.17`. That is what makes results legible to a non-technical reader, and it is why the overlay is worth the effort despite adding nothing a generator would notice.

---

## Entropy and realism

A clean ontology-driven environment is too regular to be interesting, and worse, it makes Larawan's job trivial. A model that learns six generation rules will appear to reconstruct perfectly while having learned nothing about structure. This is the single largest validity threat to the study.

Tessellator injects controlled irregularity after reconciliation and reports the amount as a study parameter.

| Parameter | Effect | Default |
|---|---|---|
| `drift_rate` | Assets no longer matching declared purpose | 0.08 |
| `shadow_it_rate` | Assets with no business justification | 0.05 |
| `legacy_rate` | Assets on unsupported versions | 0.06 |
| `orphan_entitlement_rate` | Entitlements with no role justification | 0.10 |
| `trust_anomaly_rate` | Trust edges violating declared segmentation | 0.03 |
| `documentation_lag` | Assets absent from the control layer | 0.12 |

Every injection is recorded in `entropy` with type and location.

Some generators inject their own misconfiguration. GOAD in particular ships intentional AD weaknesses. The adapter reports these during ingest so Tessellator can account for them separately rather than double-counting. Distinguishing generator-native from Tessellator-injected irregularity matters, because the former is fixed across runs and the latter is what varies with the entropy configuration.

**Report the entropy configuration with any result.** Transferability at `drift_rate = 0.0` is not comparable to transferability at `0.08`.

---

## Reconciliation

Independent generators each assume they own the world. Stitching their output is where the real work is.

**Address space.** Global CIDR allocation assigned in stage 2 and pushed into each generator config, so fragments do not collide.

**Naming.** Global naming policy applied at emit time. Generator-native names retained in `attribution`.

**Identity federation.** The interesting part. An on-prem AD forest from one generator and a cloud identity tenant from another must be joined into a coherent entitlement graph with federation trust modeled explicitly. This is where cross-boundary attack paths come from, and it is the main reason two adapters is the minimum useful number.

**Conflicts.** Overlapping claims resolved by a declared precedence order, with every resolution logged. Unresolvable conflicts fail the run rather than silently producing an inconsistent ESE.

**Integrity.** Post-reconciliation assertions: every entitlement references an existing identity, every trust edge references existing endpoints, the topology graph is connected, every non-entropy asset has a provenance chain.

---

## Determinism under delegation

Delegating materialization means delegating determinism. This is the largest engineering risk in the pivot to orchestration, and it should be tested in week one, not week ten.

**Per-adapter determinism reports.** Each adapter declares whether the generator supports seeded generation, what is known to be nondeterministic, and what mitigation is applied. Surfaced in the manifest.

**Mitigations, in order of preference.** Pass the seed through if the generator supports it. Otherwise wrap the nondeterministic component. Otherwise normalize during ingest, dropping or canonicalizing unstable fields. Otherwise pin, isolate, and document.

**Verification harness.** `tessellator verify` regenerates a run and diffs the resulting ESE-IR. Runs in CI against a fixed seed set. Any adapter that cannot pass this is not usable for the study and should be dropped rather than worked around.

**Version pinning.** Generator versions, Terraform provider versions, and ontology version are pinned in `lockfile.json` and recorded in the manifest. An unpinned provider is a silent determinism failure waiting to happen.

Note that Tessellator's own stages (2, 6, 7, 8) remain fully deterministic under a single seeded RNG. Only stage 4 is delegated, and only stage 4 needs this machinery.

---

## Architecture

```
tessellator/              the Python package
  api/                    FastAPI application
  core/
    ir/                   ESE-IR models, schema, validation, migration
    adapters/
      base.py             GeneratorAdapter protocol
      goad/
      purplecloud/
      native/             direct OSCAL emission
    plan/                 slice planning, generator selection
    allocate/             address space, naming, federation
    reconcile/            fragment stitching, conflict resolution, integrity
    overlay/              ontology provenance attachment
    entropy/              irregularity injection
    determinism.py        seeded RNG, hash verification
  cli/
  config.py               environment-backed settings
  i18n.py                 gettext bindings for all user-facing strings
  locales/                message catalogs, English source
web/                      Vite + React + TypeScript + Tailwind
schemas/ese-ir/v1/        the published JSON Schema, contract with Larawan
ontologies/
THIRD_PARTY/              upstream generator licenses
tests/
lockfile.json             pinned generator, provider, and ontology versions
```

**Backend:** Python 3.11+, FastAPI, Pydantic v2, NetworkX, Jinja2.

**Frontend:** Vite, React, TypeScript, Tailwind, D3 for topology views.

**External:** OpenTofu or Terraform, plus whatever each enabled adapter requires. Adapters declare their dependencies and Tessellator checks them at startup rather than failing mid-run.

**Persistence:** SQLite for run metadata. Artifacts on disk.

---

## Web interface

Local at `http://localhost:5173`, API at `http://localhost:8000`.

**Adapters.** Enabled generators with version, coverage report, and determinism status. A red determinism indicator is the most important thing on this screen.

**Configure.** Seed, organization size and vertical, which slices to build and which adapter owns each, control baseline, entropy sliders with defaults marked.

**Build.** Streaming progress through the nine stages, with per-adapter substatus during materialization. Reconciliation conflicts surfaced as they are resolved.

**Inspect.** Four views.

- *Topology:* force-directed graph, colored by owning adapter so composition boundaries are visible. Entropy toggle highlights injected anomalies. Federation edges emphasized.
- *Provenance:* collapsible tree from business unit to resource, answering why any asset exists.
- *Controls:* OSCAL coverage with implementation status.
- *ESE-IR:* raw browser with syntax highlighting and schema validation status.

**Compare.** Two runs side by side with structural diff. Also the view used to compare a reference ESE against a Larawan-derived one.

**Export.** ESE-IR bundle download, or copy the run identifier for Larawan.

---

## Design system

Shared with Larawan so moving between them does not feel like switching tools.

**Theme.** Light and dark via CSS custom properties. Initial value from `prefers-color-scheme`, user override in `localStorage`, applied pre-paint by inline script to prevent flash.

```css
:root {
  --bg: 0 0% 100%;
  --surface: 0 0% 98%;
  --border: 0 0% 90%;
  --text: 0 0% 12%;
  --text-muted: 0 0% 45%;
  --accent: 210 90% 45%;
  --warn: 35 85% 45%;
  --danger: 0 70% 45%;
  --ok: 150 60% 38%;
}

[data-theme="dark"] {
  --bg: 0 0% 8%;
  --surface: 0 0% 12%;
  --border: 0 0% 20%;
  --text: 0 0% 92%;
  --text-muted: 0 0% 58%;
  --accent: 210 90% 62%;
  --warn: 35 85% 60%;
  --danger: 0 70% 62%;
  --ok: 150 55% 52%;
}
```

**Typography.** One sans family for interface, one mono for identifiers, hashes, and artifact content. Identifiers are always mono, without exception. Five sizes maximum.

**Density.** Compact. This is an instrument. Consistent 4px spacing unit, no decorative whitespace.

**Color discipline.** Accent for interaction and current state only. Semantic colors only for their semantics. Adapter attribution uses a separate categorical palette with verified contrast in both themes.

**Motion.** 150ms on color and opacity only. No layout animation. Respect `prefers-reduced-motion`.

**Accessibility.** WCAG AA contrast in both themes. Full keyboard navigation. Every graph view has an accompanying table view.

---

## Optional AI assistance

**No model participates in orchestration or generation.** The features below sit at the edges and can be disabled entirely.

| Feature | What it does | Touches ESE-IR |
|---|---|---|
| Adapter scaffolding | Drafts a new adapter from generator docs | No, output reviewed and committed as code |
| Ontology authoring | Drafts generation rules for review | No |
| Narrative summary | Human-readable description of an ESE | No, read-only |
| Conflict explanation | Explains a reconciliation conflict | No |

Provider configuration is shared with Larawan and documented there. `AI_ENABLED=false` removes the dependency. CI runs with AI disabled, and determinism verification would fail if model output reached the ESE-IR path.

---

## Installation

```bash
git clone <repo> tessellator && cd tessellator

python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

cd web && npm install && cd ..

cp .env.example .env
tessellator adapters check        # verify generator dependencies before first run
make dev
```

Requires Python 3.11+, Node 20+, OpenTofu or Terraform. Enabled adapters bring their own requirements; `tessellator adapters check` reports what is missing.

---

## Configuration

```env
TESSELLATOR_OUTPUT_DIR=./out
TESSELLATOR_ONTOLOGY_DIR=./ontologies
TESSELLATOR_SCHEMA_DIR=./schemas
TESSELLATOR_ADAPTERS=goad,purplecloud,native
TESSELLATOR_DEFAULT_BASELINE=nist-800-53-rev5-moderate
TESSELLATOR_MATERIALIZE_MODE=plan          # plan | deploy
TESSELLATOR_STRICT_DETERMINISM=true
TESSELLATOR_FAIL_ON_CONFLICT=true

AI_ENABLED=false
```

`TESSELLATOR_STRICT_DETERMINISM=true` asserts at runtime that no unseeded randomness is used in Tessellator's own stages. Leave it on.

`TESSELLATOR_MATERIALIZE_MODE=plan` is the default and the right one for the study. Deploy mode exists to demonstrate that specifications are realizable, not to run experiments.

---

## CLI usage

```bash
# adapter status
tessellator adapters list
tessellator adapters check
tessellator adapters determinism            # per-adapter determinism report

# build a reference ESE
tessellator build --seed 4471 --size medium --vertical healthcare

# build a study batch
tessellator batch --count 10 --seed-base 1000 --config study.yaml

# materialize a synthesized ESE-IR from Larawan (this is G3)
tessellator build --from-ir ./larawan-out/sample-07/ese-ir.json

# verification
tessellator verify --run-id <id>            # regenerate, diff ESE-IR
tessellator validate --run-id <id>          # schema validation of all artifacts

# inspection
tessellator diff --a <run_id> --b <run_id>
tessellator export --run-id <id> --format ese-ir
```

---

## Testing

**Determinism verification.** Fixed seeds regenerated and diffed in CI. The single most important test in the repository.

**Adapter round trip.** For each adapter, `emit` then `ingest` must return an ESE-IR fragment equivalent to the input for all declared-covered fields. Lossy adapters must declare their losses in `coverage()`, and undeclared loss fails the test.

**Property tests.** Invariants over any built ESE: provenance chains complete, entitlements resolve, topology connected, entropy rates within tolerance of configuration, emitted OSCAL and SCIM valid against upstream schemas.

**Schema validation.** ESE-IR validated against its own schema; emitted OSCAL and SCIM against published upstream schemas.

**Entropy calibration.** Statistical confirmation that injection rates match configuration across many seeds.

---

## Scope

**In scope.** Orchestration and composition of existing generators. The ESE-IR format and its schema. Ontology provenance overlay. Entropy injection. Reconciliation across generator boundaries. Bidirectional adapters for two generators.

**Out of scope.** Writing new environment generators. Operating system configuration, installed packages, and application settings, which is a stated study delimitation. Realism claims beyond what the ontology and entropy parameters produce. Any form of discovery against a real environment, which Tessellator does not do at all.

**Not Tessellator's problem.** Anonymization, synthesis, and disclosure. Every Tessellator output is fully known by construction. Protection is Larawan's concern.

---

## Prior art and attribution

Tessellator orchestrates rather than replaces. The generators it drives are the work of others and carry their own licenses, which are reproduced in `THIRD_PARTY/`.

| Project | Role here |
|---|---|
| GOAD | Active Directory forest, trust, and misconfiguration generation |
| PurpleCloud | Azure and hybrid identity, Terraform code generation |
| CNAPPgoat, XMGoat | Cloud-native infrastructure (planned adapters) |
| Ludus | General virtualization orchestration (planned adapter) |
| OpenTofu, Terraform | Materialization and plan graph extraction |
| NIST OSCAL | Control and system representation |

Any published work using Tessellator should cite the underlying generators alongside Tessellator itself, since the environments are substantially their product.

---

## License and citation

Apache License 2.0. See [`LICENSE`](LICENSE).

This covers Tessellator's own code only. The generators it drives are separately licensed by their authors and are not redistributed here; their terms are reproduced in `THIRD_PARTY/` and govern any environment those generators materialize.

Record seed, configuration hash, ontology version, adapter versions, generator versions, entropy configuration, and Tessellator commit for every reported result. The generator versions matter as much as Tessellator's own, because they determine what was actually built.
