# xplane-fdau Backlog

- **Status:** Active delivery ledger and Superpowers entry point
- **Updated:** 2026-12-13

Read `ROADMAP.md` for architecture order and dependencies. Then use this file to
select one primary child slice whose prerequisites are verified. Each child
slice receives one focused plan and one independently reviewable outcome.

## Current position

- `M0` FDAU identity/native-FDR migration: `verified`.
- Governing scope amendment: approved; `xplane-fdau` owns reusable X-Plane
  FDAU, native FDR, ARINC, and FDM/FOQA-support behavior while external clients
  own all simulator I/O.
- Active design: canonical FDAU contracts; mandatory strict heavy starter
  onboarding is approved crosscutting maintenance, with
  [plan](docs/superpowers/plans/2026-10-25-strict-heavy-starter-onboarding.md) and
  [evidence](docs/reviews/2026-10-25-strict-heavy-starter-adoption.md).
- Active child: `C4.4`.
- `D1.1`, `D1.2`, and `D1.3` are verified. The statusless external `I1.0`
  handoff condition is eligible for q4xpcc Phase 24A planning reconciliation;
  `T1.3` is verified with 4/4 gates under its approved audit policy
  supplement and completed implementation plan. `T1.4` is verified with 4/4
  gates, and `T1.5` is verified with 5/5 gates; both have accepted independent
  review.
- Read the managed Active child line and Local child inventory for current
  selection and lifecycle state. Run
  `uv run python .codex/skills/backlog-status/scripts/backlog_status.py next`
  for the deterministic next action.
- D1 is design-handoff readiness, not implementation or release readiness.
- `B1.1` source-layout migration: `verified` with 5/5 gates and accepted
  independent review. `C1.1` canonical JSON and number encoding is `verified`
  with 4/4 gates and accepted independent review. `C1.2` identity, hashing,
  references, authority, and provenance is `verified` with 4/4 gates and
  accepted independent review. `C1.3` typed values and payload references is
  `verified` with 4/4 gates and accepted independent review. `C1.4` timing is
  `verified` with 4/4 gates and accepted independent review, and is locally
  integrated into main. `C1.5` is `verified` with 4/4 gates and accepted
  independent review, and is locally integrated into main.
  `C2.1` is `verified` and locally integrated into main under its
  approved [plan](docs/superpowers/plans/2026-11-01-c2-1-measurement-definition.md).
  Subagent-driven execution and independent reviews are complete; the
  [integration record](.superpowers/sdd/2026-11-01-c2-1-definition/integration.md)
  records exact fast-forward verification and cleanup. `T3.1` remains independent.
- Canonical contract design: approved with accepted independent review; `C2.1`
  has 4/4 delivery gates satisfied with committed evidence. `C2.2` has completed
  its approved [plan](docs/superpowers/plans/2026-11-01-c2-2-measurement-catalog.md)
  and is `verified` with 4/4 gates and committed evidence; native execution,
  independent review, the short-write correction, offline hygiene and external
  wheel smoke passed. Its [completion](.superpowers/sdd/2026-11-01-c2-2-catalog/completion.md)
  and [review](.superpowers/sdd/2026-11-01-c2-2-catalog/review.md) record acceptance.
  C2.2 was integrated into main at `bf852356550096d281438b19b54f4342b2906eb4`;
  main's full hygiene fallback and external Python 3.12.16 installed-wheel smoke
  passed, artifact hashes matched, and temporary feature cleanup completed.
  Detailed integration receipts are local-only under
  `.superpowers/sdd/c2-2-integration-2026-11-01/`; completion/review receipts above
  are committed. The completed selection was cleared through the guarded adapter
  on November 15. C2.4 through C4.4 retain their own delivery gates.
- C2.3 completes its approved [implementation plan](docs/superpowers/plans/2026-11-15-c2-3-source-binding-definition.md)
  through current-agent execution and fresh independent whole-branch review,
  with the parameter-domain ordering finding corrected test-first. Its
  [completion](.superpowers/sdd/2026-11-15-c2-3-binding/completion.md) and
  [review](.superpowers/sdd/2026-11-15-c2-3-binding/review.md) bind four gate
  receipts, corrected source hashes, offline hygiene and external Python
  3.12.16 installed proof. [Local integration](.superpowers/sdd/2026-11-15-c2-3-binding/integration.md)
  fast-forwarded main exactly to the verified branch, passed focused main and
  external installed-wheel checks, and removed the temporary worktree/branch.
  Raw integration and execution evidence remains local-only under
  `.superpowers/sdd/c2-3-integration-2026-11-15-db3c693/`.
- C2.3's completed selection was cleared through the guarded adapter on
  November 15. Jeff approved C2.4's corrected
  [single-child plan](docs/superpowers/plans/2026-11-15-c2-4-binding-catalog-validation.md),
  and its `planned` state and plan link were registered through the guarded
  adapter. Native execution completed all five tasks. Its
  [completion](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/completion.md) and
  [review](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/review.md) bind accepted
  independent review, full offline hygiene and external Python 3.12.16 installed
  proof. C2.4 is verified with 5/5 gates and locally integrated into main. Its
  [integration record](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/integration.md)
  records the exact fast-forward, passing focused main checks, matching artifacts,
  external installed-wheel proof and temporary worktree/branch cleanup. Raw
  integration evidence remains local-only under
  `.superpowers/sdd/c2-4-integration-2026-11-15-f58329b/`.
- C4.3 verification covers the approved inward dependency direction for all
  four canonical packages. Check direct and transitive paths into formats,
  sinks and CLI, with negative controls for a `measurements` edge and a
  canonical package reaching an adapter through another module.
- Heavy is explicitly selected; Backplane remains disabled. STRICT starter
  acceptance is incomplete, including the external cognitive-library extraction
  prerequisite. C1.4 completion does not close those starter acceptance gaps.
- Release, tag, and package publication: prohibited pending their separate
  gates and authorization.
- Ordinary Git synchronization may commit and push only through an explicit
  user request and canonical `gzs-git-sync` safeguards; this adoption does not
  itself authorize or perform a sync.

## Canonical release boundary

The ROADMAP planned release milestones assign four capability bundles to
backlog completion through C4.4, A1.9, R1.7, and P1.6 with G1. At each child
closeout, reconcile completed and remaining work in the selected release
record. When its milestones are verified, review the candidate against that
release's acceptance and publication gates. Before selecting the next release,
recalculate its version from the published baseline and the selected scope.

### Selected first-release scope and version decision — 2026-11-22

- **Baseline and target.** No published baseline, confirmed November 22 by
  `git ls-remote --tags origin` and the empty GitHub release list. The pending
  first release remains `0.1.0`.
- **Outcome.** Deliver the canonical contract kernel through `C4.4`, including
  measurement and binding catalogs, raw observations, samples, frames, timing,
  quality, schemas, and conformance fixtures. The existing native FDR kernel
  remains available. ROADMAP and the approved canonical design govern the bundle.
- **Completed.** M0, B1.1, and C1.1–C4.4 are verified. C3.1 delivers the
  [raw-observation record and schema](.superpowers/sdd/2026-11-22-c3-1-raw-observation/completion.md).
  C3.2 delivers immutable version-1 measurement samples, versioned interchange,
  and their mirrored schema with [four verified gates](.superpowers/sdd/2026-11-22-c3-2-sample/completion.md).
  C3.3 delivers [catalog and lineage validation](.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/completion.md)
  for samples and their supplied evidence closures.
  C3.4 delivers [version-1 measurement frames](.superpowers/sdd/2026-12-13-c3-4-measurement-frame/completion.md) with
  immutable evidence, canonical interchange, and a mirrored schema.
  C3.5 delivers [complete frame validation](.superpowers/sdd/2026-12-26-c3-5-frame-closure-validation/completion.md),
  including exact record references, session, stream and epoch agreement,
  and receipt ordering across clock domains.
  C4.1 verifies [the five version-1 schemas](.superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/completion.md),
  including exact family mappings, documentation byte parity and the installed
  wheel inventory across [four verified gates](#c41-schema-resource-parity-and-version-inventory).
  C4.2 delivers the [version 1 conformance corpus](.superpowers/sdd/2026-12-27-c4-2-conformance-corpus/completion.md)
  with 64 wire cases across five families and 16 catalog, timing and lineage
  checks. All four [corpus gates](#c42-accepted-rejected-and-canonical-conformance-corpus)
  passed for the reviewed implementation.
  C4.3 adds [four canonical operations](.superpowers/sdd/2026-12-27-c4-3-public-api-closure/completion.md)
  above the existing models. Its [four gates](#c43-public-api-and-contract-documentation-closure)
  cover exports, executable examples, native compatibility and import boundaries.
  C4.4 is the release readiness milestone for the first bundle.
  The [artifact matrix](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/completion.md)
  passed all five gates after independent review.
  Three Windows installations and two Linux installations passed on Python
  3.12.16. The [candidate receipt](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/gate-5.md)
  binds the retained wheel and source distribution to their tested revision.
- **Remaining.** The separate release review must resolve the acceptance
  and publication requirements below. The 0.1.0 candidate remains unpublished.
- **Later bundles.** Acquisition is planned for `0.2.0`, recording and replay
  for `0.3.0`, and native projection with G1 for `0.4.0`. Standards, FDM/FOQA,
  external consumer adoption and T3.1 remain outside these selected bundles.
  Their existing dependencies govern their delivery.
- **Compatibility and version.** The first release defines canonical wire
  version 1 with no published consumer contract to migrate. Python remains
  `>=3.12,<3.13` and runtime requirements remain empty. Metadata, runtime,
  lock metadata and CHANGELOG agree on `0.1.0`.
- **Acceptance.** Verify and independently review the included children, pass
  source and installed-wheel checks on Python 3.12, and satisfy applicable
  release acceptance including STRICT evidence. Publication requires a separate
  approved release decision. STRICT acceptance remains incomplete.
- **Release authorization workflow.** Before the first publication decision,
  review and update the [T1.3 audited release policy](docs/superpowers/specs/2026-09-05-t1-3-audit-policy-supplement-design.md#release-prohibition-as-an-audited-contract)
  and its backlog tooling. The current audit requires an open publication
  checkbox and rejects `released` child state. The replacement needs to verify
  authorization and published tag/revision/artifact evidence for the selected
  bundle while retaining a fail-closed path for unapproved publication. The
  backlog adapter remains separate from the publishing operation.
- **Version-specific tooling.** The release validator, CI, readiness workflow
  and installed-smoke invocations contain `0.1.0` literals. Before adopting
  the first successor target, make those checks derive the candidate version
  from project metadata and continue to reject disagreement with the runtime
  version, lock and artifacts. Verify the existing `0.1.0` behavior and a
  second version in the focused release-tool and workflow suites.

## Local child inventory

| Child | Outcome | Status | Depends on | Spec | Plan | Gates | Review | Resume | Reason |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `B1.1` | Source-layout migration and installed-import isolation | `verified` | `T2.2` | [design](docs/superpowers/specs/2026-08-09-src-layout-migration-design.md) | [plan](docs/superpowers/plans/2026-08-09-src-layout-migration.md) | 5/5 | [review](.superpowers/sdd/2026-08-09-src-layout-migration/review.md) | — | — |
| `C1.1` | Canonical JSON and binary64/integer encoding | `verified` | `B1.1` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-09-27-c1-1-canonical-json-number-encoding.md) | 4/4 | [review](.superpowers/sdd/2026-09-27-c1-1-canonical-json-number-encoding/review.md) | — | — |
| `C1.2` | Identity, hashing, references, authority, and provenance | `verified` | `C1.1` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-10-04-c1-2-identity-hashing-references-provenance.md) | 4/4 | [review](.superpowers/sdd/2026-10-04-c1-2-identity-hashing-references-provenance/review.md) | — | — |
| `C1.3` | Typed values and content-addressed payload references | `verified` | `C1.2` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-10-04-c1-3-typed-values-payload-references.md) | 4/4 | [review](.superpowers/sdd/2026-10-04-c1-3-typed-values-payload-references/review.md) | — | — |
| `C1.4` | Clock domains, UTC instants, anchors, and simulator timing | `verified` | `C1.2` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-10-26-c1-4-clock-domains-utc-anchors-simulator-timing.md) | 4/4 | [review](.superpowers/sdd/2026-10-26-c1-4-timing/review.md) | — | — |
| `C1.5` | Validity states and acquisition-quality vocabulary | `verified` | `C1.2` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-11-01-c1-5-validity-acquisition-quality.md) | 4/4 | [review](.superpowers/sdd/2026-11-01-c1-5-quality/review.md) | — | — |
| `C2.1` | Measurement-definition model and semantic invariants | `verified` | `C1.3`, `C1.5` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-11-01-c2-1-measurement-definition.md) | 4/4 | [review](.superpowers/sdd/2026-11-01-c2-1-definition/review.md) | — | — |
| `C2.2` | Measurement catalog, schema, ordering, and references | `verified` | `C2.1` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-11-01-c2-2-measurement-catalog.md) | 4/4 | [review](.superpowers/sdd/2026-11-01-c2-2-catalog/review.md) | — | — |
| `C2.3` | Source-binding definition and transform references | `verified` | `C2.2` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-11-15-c2-3-source-binding-definition.md) | 4/4 | [review](.superpowers/sdd/2026-11-15-c2-3-binding/review.md) | — | — |
| `C2.4` | Binding catalog and pure cross-catalog validation | `verified` | `C2.3` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-11-15-c2-4-binding-catalog-validation.md) | 5/5 | [review](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/review.md) | — | — |
| `C3.1` | Raw-observation record and schema | `verified` | `C1.3`, `C1.4`, `C1.5`, `C2.4` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-11-22-c3-1-raw-observation.md) | 4/4 | [review](.superpowers/sdd/2026-11-22-c3-1-raw-observation/review.md) | — | — |
| `C3.2` | Measurement-sample record and schema | `verified` | `C3.1` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-11-22-c3-2-measurement-sample.md) | 4/4 | [review](.superpowers/sdd/2026-11-22-c3-2-sample/review.md) | — | — |
| `C3.3` | Raw/sample lineage and cross-contract validation | `verified` | `C3.2` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-12-13-c3-3-sample-lineage-validation.md) | 4/4 | [review](.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/review.md) | — | — |
| `C3.4` | Measurement-frame record and schema | `verified` | `C3.3` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-12-13-c3-4-measurement-frame.md) | 4/4 | [review](.superpowers/sdd/2026-12-13-c3-4-measurement-frame/review.md) | — | — |
| `C3.5` | Frame closure, canonical ordering, and validation | `verified` | `C3.4` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-12-26-c3-5-frame-closure-validation.md) | 4/4 | [review](.superpowers/sdd/2026-12-26-c3-5-frame-closure-validation/review.md) | — | — |
| `C4.1` | Schema resource parity and version inventory | `verified` | `C3.5` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-12-26-c4-1-schema-resource-parity.md) | 4/4 | [review](.superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/review.md) | — | — |
| `C4.2` | Accepted, rejected, and canonical conformance corpus | `verified` | `C4.1` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-12-27-c4-2-conformance-corpus.md) | 4/4 | [review](.superpowers/sdd/2026-12-27-c4-2-conformance-corpus/review.md) | — | — |
| `C4.3` | Public API and contract documentation closure | `verified` | `C4.2` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-12-27-c4-3-public-api-closure.md) | 4/4 | [review](.superpowers/sdd/2026-12-27-c4-3-public-api-closure/review.md) | — | — |
| `C4.4` | Built/installed artifact matrix and independent review | `verified` | `C4.3` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) | [plan](docs/superpowers/plans/2026-12-28-c4-4-artifact-matrix.md) | 5/5 | [review](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/review.md) | — | — |
| `A1.1` | Acquisition-profile contracts | `queued` | `C4.4` | — | — | — | — | — | — |
| `A1.2` | Consumer demand contracts and lifecycle | `queued` | `A1.1` | — | — | — | — | — | — |
| `A1.3` | Demand compatibility, merge, and generation resolution | `queued` | `A1.2` | — | — | — | — | — | — |
| `A1.4` | Allow-listed transform registry and execution | `queued` | `C2.4`, `A1.3` | — | — | — | — | — | — |
| `A1.5` | Source/session lifecycle and epoch transitions | `queued` | `C3.5`, `A1.3` | — | — | — | — | — | — |
| `A1.6` | Cadence, downsampling, interpolation, and resampling policy | `queued` | `A1.3`, `A1.5` | — | — | — | — | — | — |
| `A1.7` | Continuity evaluator and continuity report | `queued` | `A1.5`, `A1.6` | — | — | — | — | — | — |
| `A1.8` | Generic fan-out, sink isolation, and backpressure evidence | `queued` | `A1.6`, `A1.7` | — | — | — | — | — | — |
| `A1.9` | Acquisition-session orchestration and installed closure | `queued` | `A1.4`, `A1.5`, `A1.6`, `A1.7`, `A1.8` | — | — | — | — | — | — |
| `R1.1` | Recording-session descriptor and artifact identities | `queued` | `A1.9` | — | — | — | — | — | — |
| `R1.2` | Canonical archive logical format and raw-retention model | `queued` | `R1.1` | — | — | — | — | — | — |
| `R1.3` | Checkpointed writer and atomic/no-replace publication | `queued` | `R1.2` | — | — | — | — | — | — |
| `R1.4` | Artifact manifest graph, integrity, and relationships | `queued` | `R1.3` | — | — | — | — | — | — |
| `R1.5` | Partial-artifact recovery and terminal results | `queued` | `R1.3`, `R1.4` | — | — | — | — | — | — |
| `R1.6` | Deterministic replay source and epoch semantics | `queued` | `R1.5` | — | — | — | — | — | — |
| `R1.7` | Long-session, corruption, recovery, and replay closure | `queued` | `R1.6` | — | — | — | — | — | — |
| `P1.1` | Projection-profile and field-mapping contracts | `queued` | `R1.7` | — | — | — | — | — | — |
| `P1.2` | Mandatory native trajectory-spine projection | `queued` | `P1.1` | — | — | — | — | — | — |
| `P1.3` | Version-4 DataRef extension projection | `queued` | `P1.2` | — | — | — | — | — | — |
| `P1.4` | Projection timing and resampling behavior | `queued` | `P1.1`, `A1.6` | — | — | — | — | — | — |
| `P1.5` | Omission, default, conversion, and precision-loss report | `queued` | `P1.2`, `P1.3`, `P1.4` | — | — | — | — | — | — |
| `P1.6` | End-to-end canonical-to-native-sink verification | `queued` | `P1.5` | — | — | — | — | — | — |
| `D1.1` | Canonical C1–C4 design approval | `verified` | `T1.2` | [design](docs/superpowers/specs/2026-08-22-q4xpcc-contract-handoff-readiness-design.md) | [plan](docs/superpowers/plans/2026-08-23-d1-1-canonical-design-approval.md) | 4/4 | [review](.superpowers/sdd/2026-08-23-d1-1-canonical-design-approval/review.md) | — | — |
| `D1.2` | Acquisition, recording, projection, and pinning contract design | `verified` | `D1.1` | [design](docs/superpowers/specs/2026-08-23-xplane-fdau-acquisition-recording-projection-pinning-contracts-design.md) | [plan](docs/superpowers/plans/2026-08-23-d1-2-acquisition-recording-projection-pinning-contracts.md) | 4/4 | [review](.superpowers/sdd/2026-08-23-d1-2-acquisition-recording-projection-pinning-contracts/review.md) | — | — |
| `D1.3` | Reviewed q4xpcc Phase 24A handoff | `verified` | `D1.2` | [design](docs/superpowers/specs/2026-08-22-q4xpcc-contract-handoff-readiness-design.md) | [plan](docs/superpowers/plans/2026-09-05-d1-3-q4xpcc-handoff.md) | 4/4 | [review](.superpowers/sdd/2026-09-05-d1-3-q4xpcc-handoff/review.md) | — | — |
| `S1.1` | Edition-pinned standards baseline and traceability contract | `queued` | `C4.4` | — | — | — | — | — | — |
| `S2.1` | ARINC 717 profile specification | `blocked` | `S1.1`, `R1.7` | — | — | — | — | `queued` | Licensed edition-pinned source is unavailable. |
| `S2.2` | ARINC 717 codec and conformance corpus | `blocked` | `S2.1` | — | — | — | — | `queued` | Licensed edition-pinned source is unavailable. |
| `S3.1` | ARINC 647A/FRED configuration boundary | `blocked` | `S1.1` | — | — | — | — | `queued` | Licensed edition-pinned source is unavailable. |
| `S4.1` | ARINC 429 profile for a concrete source or target | `blocked` | `S1.1` | — | — | — | — | `queued` | A licensed source and concrete use case are unavailable. |
| `F1.1` | AC 120-82 terminology, analysis ports, profiles, evidence, and finding contracts | `queued` | `C4.4`, `R1.7` | [architecture](docs/architecture/xplane_fdau_core_scope_amendment.md) | — | 0/4 | — | — | — |
| `F1.2` | Evidence qualification, flight/phase segmentation, and derived-parameter provenance | `queued` | `F1.1`, `A1.7` | [architecture](docs/architecture/xplane_fdau_core_scope_amendment.md) | — | 0/4 | — | — | — |
| `F1.3` | Versioned event sets, prerequisites, detection, and severity | `queued` | `F1.2` | [architecture](docs/architecture/xplane_fdau_core_scope_amendment.md) | — | 0/4 | — | — | — |
| `F1.4` | Candidate/validated finding lifecycle and auditable review records | `queued` | `F1.3` | [architecture](docs/architecture/xplane_fdau_core_scope_amendment.md) | — | 0/4 | — | — | — |
| `F1.5` | Comparable-profile aggregation, trend analysis, and report projections | `queued` | `F1.4` | [architecture](docs/architecture/xplane_fdau_core_scope_amendment.md) | — | 0/4 | — | — | — |
| `F1.6` | De-identification/security/retention policy ports and end-to-end analysis conformance | `queued` | `F1.5` | [architecture](docs/architecture/xplane_fdau_core_scope_amendment.md) | — | 0/4 | — | — | — |
| `T1.1` | Markdown authority contract and explicit inventory normalization | `verified` | `M0` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-backlog-status-skill-design.md) | [plan](docs/superpowers/plans/2026-08-15-xplane-fdau-backlog-authority-normalization.md) | 4/4 | [review](.superpowers/sdd/2026-08-15-t1-1-backlog-authority-normalization/review.md) | — | — |
| `T1.2` | Typed parser, status report, and versioned JSON | `verified` | `T1.1` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-backlog-status-skill-design.md) | [plan](docs/superpowers/plans/2026-08-16-xplane-fdau-typed-backlog-status-reporting.md) | 4/4 | [review](.superpowers/sdd/2026-08-16-t1-2-typed-backlog-status-reporting/review.md) | — | — |
| `T1.3` | Structural audit and spec/plan adherence | `verified` | `T1.2` | [design](docs/superpowers/specs/2026-09-05-t1-3-audit-policy-supplement-design.md) | [plan](docs/superpowers/plans/2026-09-05-t1-3-structural-audit.md) | 4/4 | [review](.superpowers/sdd/2026-09-05-t1-3-structural-audit/review.md) | — | — |
| `T1.4` | Deterministic next-action selection | `verified` | `T1.3` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-backlog-status-skill-design.md) | [plan](docs/superpowers/plans/2026-09-06-t1-4-deterministic-next-action-selection.md) | 4/4 | [review](.superpowers/sdd/2026-09-06-t1-4-deterministic-next-action-selection/review.md) | — | — |
| `T1.5` | Guarded child-state and gate-evidence mutations | `verified` | `T1.3`, `T1.4` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-backlog-status-skill-design.md) | [plan](docs/superpowers/plans/2026-09-06-t1-5-guarded-child-state-mutations.md) | 5/5 | [review](.superpowers/sdd/2026-09-06-t1-5-guarded-child-state-mutations/review.md) | — | — |
| `T1.6` | Skill, session-entry, hygiene, and artifact closure | `verified` | `T1.5` | [design](docs/superpowers/specs/2026-08-09-xplane-fdau-backlog-status-skill-design.md) | [plan](docs/superpowers/plans/2026-09-07-t1-6-skill-session-hygiene-artifact-closure.md) | 5/5 | [review](.superpowers/sdd/2026-09-07-t1-6-skill-session-hygiene-artifact-closure/review.md) | — | — |
| `T2.1` | Project repository-hygiene adapter and fresh artifact verification | `verified` | `T1.6` | [design](docs/superpowers/specs/2026-08-15-xplane-fdau-local-workflow-skills-design.md) | [plan](docs/superpowers/plans/2026-09-19-t2-1-repository-hygiene-artifact-verification.md) | 5/5 | [review](.superpowers/sdd/2026-09-19-t2-1-repository-hygiene-artifact-verification/review.md) | — | — |
| `T2.2` | Governed dependency and toolchain refresh | `verified` | `T2.1` | [design](docs/superpowers/specs/2026-08-15-xplane-fdau-local-workflow-skills-design.md) | [plan](docs/superpowers/plans/2026-09-19-t2-2-dependency-toolchain-refresh.md) | 4/4 | [review](.superpowers/sdd/2026-09-19-t2-2-dependency-toolchain-refresh/review.md) | — | — |
| `T3.1` | Guarded Git synchronization adapter | `specified` | `T2.1` | [design](docs/superpowers/specs/2026-08-15-xplane-fdau-local-workflow-skills-design.md) | — | 0/5 | — | — | — |

## Local-child acceptance gates

### B1.1 — Source-layout migration and installed-import isolation

- [x] The complete runtime package exists only under `src/xplane_fdau` and
      `uv_build` uses `module-root = "src"`. — Evidence: [verification](.superpowers/sdd/2026-08-09-src-layout-migration/gate-1.md)
- [x] Quality, coverage, import-boundary, documentation, and release tooling
      address the new physical source root without weakening existing checks. — Evidence: [verification](.superpowers/sdd/2026-08-09-src-layout-migration/gate-2.md)
- [x] Repository-root and installed-wheel tests prove imports resolve through
      the installed project rather than a top-level checkout package. — Evidence: [verification](.superpowers/sdd/2026-08-09-src-layout-migration/gate-3.md)
- [x] Wheel members and public imports remain unchanged while source-archive
      members use the required `src/xplane_fdau` path. — Evidence: [verification](.superpowers/sdd/2026-08-09-src-layout-migration/gate-4.md)
- [x] The full quality, strict documentation, distribution, and
      installed-artifact gates pass with no release, tag, or package publication. — Evidence: [verification](.superpowers/sdd/2026-08-09-src-layout-migration/gate-5.md)

### C1.1 — Canonical JSON and binary64/integer encoding

- [x] Exact UTF-8, Unicode, object-key, array, string-escaping, and final-LF
      vectors pass. — Evidence: [verification](.superpowers/sdd/2026-09-27-c1-1-canonical-json-number-encoding/gate-1.md)
- [x] Signed 64-bit integer and finite binary64 canonical lexical vectors pass. — Evidence: [verification](.superpowers/sdd/2026-09-27-c1-1-canonical-json-number-encoding/gate-2.md)
- [x] Duplicate keys, non-NFC/surrogate text, overflow, and non-finite values
      fail with exact error context. — Evidence: [verification](.superpowers/sdd/2026-09-27-c1-1-canonical-json-number-encoding/gate-3.md)
- [x] Canonical bytes and SHA-256 results are deterministic without relying on
      incidental `json.dumps()` float spelling. — Evidence: [verification](.superpowers/sdd/2026-09-27-c1-1-canonical-json-number-encoding/gate-4.md)

### C1.2 — Identity, hashing, references, authority, and provenance

- [x] Semantic IDs, revisions, UUIDs, generations, and sequences enforce exact
      syntax and range. — Evidence: [verification](.superpowers/sdd/2026-10-04-c1-2-identity-hashing-references-provenance/gate-1.md)
- [x] Definition and record self-hashes use the specified canonical preimages. — Evidence: [verification](.superpowers/sdd/2026-10-04-c1-2-identity-hashing-references-provenance/gate-2.md)
- [x] Definition/record references pin identity, revision/version, and hash. — Evidence: [verification](.superpowers/sdd/2026-10-04-c1-2-identity-hashing-references-provenance/gate-3.md)
- [x] Authority, provenance, and producer values are immutable and round-trip. — Evidence: [verification](.superpowers/sdd/2026-10-04-c1-2-identity-hashing-references-provenance/gate-4.md)

### C1.3 — Typed values and content-addressed payload references

- [x] Boolean, integer, real, string, enumeration, vector, array, and byte-only
      representations retain exact type and order. — Evidence: [verification](.superpowers/sdd/2026-10-04-c1-3-typed-values-payload-references/gate-1.md)
- [x] Boolean/numeric coercion, unauthorized nulls, invalid shapes, and invalid
      enum values fail closed. — Evidence: [verification](.superpowers/sdd/2026-10-04-c1-3-typed-values-payload-references/gate-2.md)
- [x] Payload references preserve media type, length, hash, role, and retention
      status without reading storage. — Evidence: [verification](.superpowers/sdd/2026-10-04-c1-3-typed-values-payload-references/gate-3.md)
- [x] Programmatic and loaded validation produce equivalent property paths. — Evidence: [verification](.superpowers/sdd/2026-10-04-c1-3-typed-values-payload-references/gate-4.md)

### C1.4 — Clock domains, UTC instants, anchors, and simulator timing

- [x] Clock domains/readings preserve unit, resolution, origin, scope, and
      producer identity. — Evidence: [verification](.superpowers/sdd/2026-10-26-c1-4-timing/gate-1.md)
- [x] UTC instants preserve exact nanosecond text and explicit `Z`. — Evidence: [verification](.superpowers/sdd/2026-10-26-c1-4-timing/gate-2.md)
- [x] Same-domain comparison succeeds while unrelated-domain comparison fails. — Evidence: [verification](.superpowers/sdd/2026-10-26-c1-4-timing/gate-3.md)
- [x] Clock anchors, uncertainty, source timing, simulator timing, replay/pause,
      cycle, and acquisition-phase values round-trip without invention. — Evidence: [verification](.superpowers/sdd/2026-10-26-c1-4-timing/gate-4.md)

### C1.5 — Validity states and acquisition-quality vocabulary

- [x] Validity is a closed state independent of quality flags. — Evidence: [verification](.superpowers/sdd/2026-11-01-c1-5-quality/gate-1.md)
- [x] Quality flags are closed, unique, and lexically ordered. — Evidence: [verification](.superpowers/sdd/2026-11-01-c1-5-quality/gate-2.md)
- [x] Empty quality flags do not manufacture validity. — Evidence: [verification](.superpowers/sdd/2026-11-01-c1-5-quality/gate-3.md)
- [x] Operational findings and tolerances cannot enter acquisition quality. — Evidence: [verification](.superpowers/sdd/2026-11-01-c1-5-quality/gate-4.md)

### C2.1 — Measurement-definition model and semantic invariants

- [x] Representation-specific, unit/unitless, frame/datum/axis, precision,
      resolution, range, and enumeration invariants pass. — Evidence: [verification](.superpowers/sdd/2026-11-01-c2-1-definition/gate-1.md)
- [x] Freshness, interpolation, discontinuity, sensitivity, applicability, and
      provenance fields are explicit. — Evidence: [verification](.superpowers/sdd/2026-11-01-c2-1-definition/gate-2.md)
- [x] Irrelevant representation fields and semantic revision mismatches fail. — Evidence: [verification](.superpowers/sdd/2026-11-01-c2-1-definition/gate-3.md)
- [x] Synthetic definitions are immutable, hash-stable, and round-trip. — Evidence: [verification](.superpowers/sdd/2026-11-01-c2-1-definition/gate-4.md)

### C2.2 — Measurement catalog, schema, ordering, and references

- [x] Catalog ID/revision/hash, authority, provenance, scope, and definition
      ordering are exact. — Evidence: [verification](.superpowers/sdd/2026-11-01-c2-2-catalog/gate-1.md)
- [x] Duplicate or noncanonical definition order fails closed. — Evidence: [verification](.superpowers/sdd/2026-11-01-c2-2-catalog/gate-2.md)
- [x] Version-1 measurement-catalog schema matches runtime shape. — Evidence: [verification](.superpowers/sdd/2026-11-01-c2-2-catalog/gate-3.md)
- [x] No provider resource identity or stock X-Plane catalog content ships. — Evidence: [verification](.superpowers/sdd/2026-11-01-c2-2-catalog/gate-4.md)

### C2.3 — Source-binding definition and transform references

- [x] Each binding pins one exact measurement reference. — Evidence: [verification](.superpowers/sdd/2026-11-15-c2-3-binding/gate-1.md)
- [x] Provider/adapter, resource, expected/observed shape boundary, native unit,
      applicability, dependencies, companions, phase, and replay policy are
      explicit. — Evidence: [verification](.superpowers/sdd/2026-11-15-c2-3-binding/gate-2.md)
- [x] Transform/calibration references contain identity and data-only parameters,
      never executable expressions. — Evidence: [verification](.superpowers/sdd/2026-11-15-c2-3-binding/gate-3.md)
- [x] Failure dispositions and irrelevant fields fail closed. — Evidence: [verification](.superpowers/sdd/2026-11-15-c2-3-binding/gate-4.md)

### C2.4 — Binding catalog and pure cross-catalog validation

- [x] Binding catalog identity, ordering, uniqueness, schema, and hashes pass. — Evidence: [verification](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/gate-1.md)
- [x] Missing or mismatched measurement references fail. — Evidence: [verification](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/gate-2.md)
- [x] Direct bindings enforce unit/representation/shape/payload/applicability parity. — Evidence: [verification](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/gate-3.md)
- [x] Failure dispositions incompatible with measurement quality or validity
      authorization fail during cross-catalog validation. — Evidence: [verification](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/gate-4.md)
- [x] Transformed bindings validate declarations without executing or claiming algorithm
      conformance. — Evidence: [verification](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/gate-5.md)

### C3.1 — Raw-observation record and schema

- [x] Provider/adapter/resource, generations, type/shape, timing, status, and
      value evidence round-trip exactly. — Evidence: [verification](.superpowers/sdd/2026-11-22-c3-1-raw-observation/gate-1.md)
- [x] Inline value, payload reference, and absent value are mutually exclusive. — Evidence: [verification](.superpowers/sdd/2026-11-22-c3-1-raw-observation/gate-2.md)
- [x] Status/value combinations enforce the approved matrix. — Evidence: [verification](.superpowers/sdd/2026-11-22-c3-1-raw-observation/gate-3.md)
- [x] Receiver timing is never relabeled as source timing. — Evidence: [verification](.superpowers/sdd/2026-11-22-c3-1-raw-observation/gate-4.md)

### C3.2 — Measurement-sample record and schema

- [x] Sample/session/stream/epoch/sequence and exact definition references pass. — Evidence: [verification](.superpowers/sdd/2026-11-22-c3-2-sample/gate-1.md)
- [x] Normalized value/unit, applied transforms, validity, quality, and freshness
      obey local invariants. — Evidence: [verification](.superpowers/sdd/2026-11-22-c3-2-sample/gate-2.md)
- [x] Absent or failed normalization cannot contain a fabricated value. — Evidence: [verification](.superpowers/sdd/2026-11-22-c3-2-sample/gate-3.md)
- [x] Version-1 sample schema matches runtime shape and canonical hash. — Evidence: [verification](.superpowers/sdd/2026-11-22-c3-2-sample/gate-4.md)

### C3.3 — Raw/sample lineage and cross-contract validation

- [x] Every sample reaches every consumed observation through a complete record or
      immutable record reference. — Evidence: [verification](.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/gate-1.md)
- [x] Ordered derivation algorithm inputs remain intact and cycle-free within the
      supplied validation closure. — Evidence: [verification](.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/gate-2.md)
- [x] Catalog-resolved sample representation, unit, payload, range, binding, status, and
      quality validation passes. — Evidence: [verification](.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/gate-3.md)
- [x] Missing, mismatched, or stale lineage fails with exact context. — Evidence: [verification](.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/gate-4.md)

### C3.4 — Measurement-frame record and schema

- [x] Frame identity, acquisition instant, samples, observations, producer, and
      limitations round-trip. — Evidence: [verification](.superpowers/sdd/2026-12-13-c3-4-measurement-frame/gate-1.md)
- [x] Complete raw observations preserve arrival order. — Evidence: [verification](.superpowers/sdd/2026-12-13-c3-4-measurement-frame/gate-2.md)
- [x] Samples preserve canonical semantic order and use frame-local observation
      references. — Evidence: [verification](.superpowers/sdd/2026-12-13-c3-4-measurement-frame/gate-3.md)
- [x] Version-1 frame schema matches runtime shape and canonical hash. — Evidence: [verification](.superpowers/sdd/2026-12-13-c3-4-measurement-frame/gate-4.md)

### C3.5 — Frame closure, canonical ordering, and validation

- [x] Sample and observation identities are unique and reference closure is
      complete. — Evidence: [verification](.superpowers/sdd/2026-12-26-c3-5-frame-closure-validation/gate-1.md)
- [x] Noncanonical sample order fails rather than being silently rewritten. — Evidence: [verification](.superpowers/sdd/2026-12-26-c3-5-frame-closure-validation/gate-2.md)
- [x] Frame/session/stream/epoch/timing conflicts fail with exact context. — Evidence: [verification](.superpowers/sdd/2026-12-26-c3-5-frame-closure-validation/gate-3.md)
- [x] Multiple corroborating bindings for one measurement are accepted. — Evidence: [verification](.superpowers/sdd/2026-12-26-c3-5-frame-closure-validation/gate-4.md)

### C4.1 — Schema resource parity and version inventory

- [x] All five version-1 schema resources have exact IDs and family mappings. — Evidence: [verification](.superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/gate-1.md)
- [x] Packaged and documentation schema copies are byte-identical. — Evidence: [verification](.superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/gate-2.md)
- [x] Schema inventory rejects missing, duplicate, or unrecognized families. — Evidence: [verification](.superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/gate-3.md)
- [x] Installed resources contain no provider or standards implementation. — Evidence: [verification](.superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/gate-4.md)

### C4.2 — Accepted, rejected, and canonical conformance corpus

- [x] Manifest covers accepted, rejected, and canonical cases for every family. — Evidence: [verification](.superpowers/sdd/2026-12-27-c4-2-conformance-corpus/gate-1.md)
- [x] Rejected cases pin expected error class and JSON property path. — Evidence: [verification](.superpowers/sdd/2026-12-27-c4-2-conformance-corpus/gate-2.md)
- [x] Accepted cases pin canonical bytes and SHA-256. — Evidence: [verification](.superpowers/sdd/2026-12-27-c4-2-conformance-corpus/gate-3.md)
- [x] Boundary corpus covers numeric, Unicode, timing, ordering, lineage, and
      reference semantics. — Evidence: [verification](.superpowers/sdd/2026-12-27-c4-2-conformance-corpus/gate-4.md)

### C4.3 — Public API and contract documentation closure

- [x] Root package remains version-only; semantic packages expose exact owned
      names. — Evidence: [verification](.superpowers/sdd/2026-12-27-c4-3-public-api-closure/gate-1.md)
- [x] Documentation distinguishes measurement/binding, observation/sample,
      FDAU/ARINC frames, and acquisition/operational quality. — Evidence: [verification](.superpowers/sdd/2026-12-27-c4-3-public-api-closure/gate-2.md)
- [x] Native FDR APIs and documentation remain unchanged and green. — Evidence: [verification](.superpowers/sdd/2026-12-27-c4-3-public-api-closure/gate-3.md)
- [x] Runtime import-boundary tests reject providers, hosts, networks, and
      third-party imports. — Evidence: [verification](.superpowers/sdd/2026-12-27-c4-3-public-api-closure/gate-4.md)

### C4.4 — Built/installed artifact matrix and independent review

- [x] Complete `unittest` and repository quality gates pass. — Evidence: [verification](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/gate-1.md)
- [x] Fresh wheel/sdist contain exact schemas, fixtures/resources, and no runtime
      dependency or provider content. — Evidence: [verification](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/gate-2.md)
- [x] Installed-wheel smoke passes on supported Python 3.12 outside the
      checkout. — Evidence: [verification](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/gate-3.md)
- [x] Independent review has no unresolved load-bearing finding. — Evidence: [verification](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/gate-4.md)
- [x] Record the exact `0.1.0` candidate revision and artifact hashes for the
      separate release review and publication decision. — Evidence: [verification](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/gate-5.md)

### D1.1 — Canonical C1–C4 design approval

- [x] the canonical design has approved governance metadata and no unresolved
      placeholder, contradiction, ambiguity, or load-bearing review finding; —
      Evidence: [verification](.superpowers/sdd/2026-08-23-d1-1-canonical-design-approval/gate-1.md)
- [x] canonical JSON, hashing, identity, provenance, measurement, binding, raw
      observation, sample, frame, clock/timing, validity, quality, schema, fixture,
      and Python/native conformance decisions are exact and versioned; — Evidence:
      [verification](.superpowers/sdd/2026-08-23-d1-1-canonical-design-approval/gate-2.md)
- [x] ownership and dependency direction remain consistent with the approved
      scope amendment and distinguish FDAU acquisition quality from q4xpcc
      operational policy and findings; and — Evidence:
      [verification](.superpowers/sdd/2026-08-23-d1-1-canonical-design-approval/gate-3.md)
- [x] the approved design is linked from `C1.1` through `C4.4`, and those children
      advance only to `specified`, with zero delivery gates satisfied and no
      implementation-plan, review, artifact, or release evidence. — Evidence:
      [verification](.superpowers/sdd/2026-08-23-d1-1-canonical-design-approval/gate-4.md)

### D1.2 — Acquisition, recording, projection, and pinning contract design

- [x] this one approved design fixes the A1/R1/P1 contract shapes and policies needed by
      all four q4xpcc Phase 24A Slice 2 plans, including acquisition, continuity,
      fan-out, recording, recovery, replay, native-FDR projection, deployment, and
      conformance planning surfaces; — Evidence:
      [verification](.superpowers/sdd/2026-08-23-d1-2-acquisition-recording-projection-pinning-contracts/gate-1.md)
- [x] every family has an exact identity/version boundary, fields, invariants,
      references, runtime outcomes, error boundary, delivery ownership boundary, and
      future schema/conformance path, with closed failure codes and deterministic
      validation/causal precedence; — Evidence:
      [verification](.superpowers/sdd/2026-08-23-d1-2-acquisition-recording-projection-pinning-contracts/gate-2.md)
- [x] installed-wheel and reproducibly bundled deployment, independently trusted
      expected version/revision/artifact/conformance pins, mode-specific metadata
      evidence, delivered-file hashes, conformance, and closed-world no-divergent-subset
      proof are explicit without requiring or fabricating a current release; and — Evidence:
      [verification](.superpowers/sdd/2026-08-23-d1-2-acquisition-recording-projection-pinning-contracts/gate-3.md)
- [x] independent review reports no unresolved load-bearing ambiguity; native FDR,
      ARINC, FDM/FOQA, q4xpcc, and external-client boundaries remain consistent with the
      approved scope amendment; the approved contract-only design is recorded as binding
      input for later A1/R1/P1 specifications; and every implementation, schema,
      fixture, artifact, adoption, release, push, tag, and publication gate remains
      unsatisfied without advancing any A1, R1, P1, S, or F1 child. — Evidence:
      [verification](.superpowers/sdd/2026-08-23-d1-2-acquisition-recording-projection-pinning-contracts/gate-4.md)

### D1.3 — Reviewed q4xpcc Phase 24A handoff

- [x] D1.1 and D1.2 are verified with committed review evidence and no unresolved
      load-bearing finding; — Evidence:
      [verification](.superpowers/sdd/2026-09-05-d1-3-q4xpcc-handoff/gate-1.md)
- [x] `HANDOFF.md` and the concise q4xpcc brief agree with the approved designs
      and distinguish design readiness from implementation and adoption; — Evidence:
      [verification](.superpowers/sdd/2026-09-05-d1-3-q4xpcc-handoff/gate-2.md)
- [x] the brief is emitted from a clean committed state and identifies its exact
      local HEAD revision; and — Evidence:
      [verification](.superpowers/sdd/2026-09-05-d1-3-q4xpcc-handoff/gate-3.md)
- [x] successful D1.3 verification makes the statusless `I1.0` handoff condition
      eligible to be reported as the next action without changing `I1.1`, `I1.2`,
      G1, release, push, tag, or publication authorization. — Evidence:
      [verification](.superpowers/sdd/2026-09-05-d1-3-q4xpcc-handoff/gate-4.md)

### F1.1 — AC 120-82 terminology, analysis ports, profiles, evidence, and finding contracts

- [ ] A reviewed local specification maps FAA AC 120-82 technical concepts to
      X-Plane-specific core contracts without claiming an approved FOQA
      program.
- [ ] Standard-library-only input/output ports define canonical evidence,
      versioned analysis profiles, candidate findings, and validated findings.
- [ ] Acquisition quality and operational findings are distinct types with
      explicit provenance and no simulator or host imports.
- [ ] Schema, API, fixture, installed-wheel, and independent-review evidence
      passes on supported Python 3.12.

### F1.2 — Evidence qualification, flight/phase segmentation, and derived-parameter provenance

- [ ] Evidence qualification consumes canonical validity, timing, continuity,
      and lineage without silently accepting incomplete input.
- [ ] Flight and phase segmentation is deterministic under an explicit,
      versioned profile and preserves boundary rationale.
- [ ] Every derived parameter records its algorithm identity, inputs, units,
      version, and loss/quality disposition.
- [ ] Accepted/rejected fixtures, replay equivalence, installed-wheel tests,
      and independent review pass without transport dependencies.

### F1.3 — Versioned event sets, prerequisites, detection, and severity

- [ ] Event definitions declare required measurements, units, sampling and
      continuity assumptions, aircraft/profile context, and source authority.
- [ ] Event-set and rule versions are immutable identities and historical
      results retain the version that produced them.
- [ ] Detection and severity classification are deterministic for live-fed and
      replayed canonical evidence with identical inputs.
- [ ] Boundary, missing-evidence, derived-value, and conformance fixtures plus
      independent review pass on supported Python 3.12.

### F1.4 — Candidate/validated finding lifecycle and auditable review records

- [ ] Threshold detection produces a candidate finding and never silently
      equates it with a validated operational event.
- [ ] Review records preserve reviewer role, disposition, rationale, evidence
      references, timestamps, and prior state without owning identity custody.
- [ ] Invalid, duplicate, stale-profile, and conflicting-review transitions
      fail closed with typed errors and retained audit context.
- [ ] Deterministic lifecycle fixtures, installed-wheel tests, and independent
      review pass without embedding organizational authorization policy.

### F1.5 — Comparable-profile aggregation, trend analysis, and report projections

- [ ] Aggregation groups findings by explicit dimensions and retains counts,
      denominators, profile versions, and evidence-quality exclusions.
- [ ] Trend comparisons reject incompatible definitions or normalize them
      through an explicit, provenance-bearing policy.
- [ ] Reports are deterministic projections from preserved findings and
      aggregates rather than the system of record.
- [ ] Statistical boundary fixtures, replay equivalence, installed-wheel
      verification, and independent review pass using only the standard library.

### F1.6 — De-identification/security/retention policy ports and end-to-end analysis conformance

- [ ] De-identification is an explicit, testable, provenance-bearing
      transformation and never an undocumented field deletion.
- [ ] Classification, access, retention, correction, and feedback metadata use
      ports that leave enforcement and organizational authority to clients.
- [ ] End-to-end canonical evidence through findings, review, aggregation, and
      reports is deterministic and preserves all version boundaries.
- [ ] Security, privacy, artifact-exclusion, Python 3.12, documentation,
      and independent-review gates pass without regulatory claims.

### T1.1 — Markdown authority contract and explicit inventory normalization

- [x] Roadmap milestones, epics, local children, release gates, and external
      boundaries have exact nonoverlapping contracts. — Evidence: [verification](.superpowers/sdd/2026-08-15-t1-1-backlog-authority-normalization/gate-1.md)
- [x] `BACKLOG.md` is the only mutable delivery-state authority. — Evidence: [verification](.superpowers/sdd/2026-08-15-t1-1-backlog-authority-normalization/gate-2.md)
- [x] Every local child has one explicit inventory row; external boundaries
      have no local delivery status. — Evidence: [verification](.superpowers/sdd/2026-08-15-t1-1-backlog-authority-normalization/gate-3.md)
- [x] Existing specs and plans have valid governance metadata or an explicit
      historical disposition. — Evidence: [verification](.superpowers/sdd/2026-08-15-t1-1-backlog-authority-normalization/gate-4.md)

### T1.2 — Typed parser, status report, and versioned JSON

- [x] Frozen typed models and the strict Markdown parser pass valid and
      malformed fixture cases. — Evidence: [verification](.superpowers/sdd/2026-08-16-t1-2-typed-backlog-status-reporting/gate-1.md)
- [x] Human status reports the complete roadmap inventory and local delivery
      state without inferring completion. — Evidence: [verification](.superpowers/sdd/2026-08-16-t1-2-typed-backlog-status-reporting/gate-2.md)
- [x] JSON schema version 1 matches the exact documented shape and ordering. — Evidence: [verification](.superpowers/sdd/2026-08-16-t1-2-typed-backlog-status-reporting/gate-3.md)
- [x] The migrated current repository parses and reports without a structural
      finding. — Evidence: [verification](.superpowers/sdd/2026-08-16-t1-2-typed-backlog-status-reporting/gate-4.md)

### T1.3 — Structural audit and spec/plan adherence

- [x] Identity, kind, dependency, cycle, lifecycle, gate-count, and link rules
      fail closed with stable finding codes. — Evidence: [verification](.superpowers/sdd/2026-09-05-t1-3-structural-audit/gate-1.md)
- [x] Multi-child governing designs, single-child plans, and historical
      artifacts follow the exact metadata contract. — Evidence: [verification](.superpowers/sdd/2026-09-05-t1-3-structural-audit/gate-2.md)
- [x] Lifecycle prerequisites and eligible evidence are validated without
      treating presence as proof. — Evidence: [verification](.superpowers/sdd/2026-09-05-t1-3-structural-audit/gate-3.md)
- [x] Audit reports all independent findings with file, line, node, and exact
      context and returns a blocking result when required. — Evidence: [verification](.superpowers/sdd/2026-09-05-t1-3-structural-audit/gate-4.md)

### T1.4 — Deterministic next-action selection

- [x] A selected local child resumes at its exact Superpowers lifecycle stage. — Evidence: [verification](.superpowers/sdd/2026-09-06-t1-4-deterministic-next-action-selection/gate-1.md)
- [x] With no selection, the first dependency-ready local child is recommended
      in roadmap order. — Evidence: [verification](.superpowers/sdd/2026-09-06-t1-4-deterministic-next-action-selection/gate-2.md)
- [x] Blocking findings or a blocked selected child stop recommendation without
      silent substitution. — Evidence: [verification](.superpowers/sdd/2026-09-06-t1-4-deterministic-next-action-selection/gate-3.md)
- [x] Milestones, epics, release gates, and external boundaries are never
      recommended as implementation children. — Evidence: [verification](.superpowers/sdd/2026-09-06-t1-4-deterministic-next-action-selection/gate-4.md)

### T1.5 — Guarded child-state and gate-evidence mutations

- [x] Every mutation is dry-run-first and requires explicit apply authority. — Evidence: [verification](.superpowers/sdd/2026-09-06-t1-5-guarded-child-state-mutations/gate-1.md)
- [x] Expected selection/state/gate values and target hashes reject stale
      changes. — Evidence: [verification](.superpowers/sdd/2026-09-06-t1-5-guarded-child-state-mutations/gate-2.md)
- [x] Selection and lifecycle transitions enforce the exact transition graph
      and prerequisites. — Evidence: [verification](.superpowers/sdd/2026-09-06-t1-5-guarded-child-state-mutations/gate-3.md)
- [x] Gate recording and reopening enforce the typed evidence contract. — Evidence: [verification](.superpowers/sdd/2026-09-06-t1-5-guarded-child-state-mutations/gate-4.md)
- [x] Candidate validation, atomic publication, failure cleanup, and unrelated
      Markdown preservation pass. — Evidence: [verification](.superpowers/sdd/2026-09-06-t1-5-guarded-child-state-mutations/gate-5.md)

### T1.6 — Skill, session-entry, hygiene, and artifact closure

- [x] Project-local skill triggers for status, resume, adherence, next action,
      and controlled state requests. — Evidence: [verification](.superpowers/sdd/2026-09-07-t1-6-skill-session-hygiene-artifact-closure/gate-1.md)
- [x] Session instructions and the concise handoff pointer invoke the backlog
      workflow without creating another state authority. — Evidence: [verification](.superpowers/sdd/2026-09-07-t1-6-skill-session-hygiene-artifact-closure/gate-2.md)
- [x] Full hygiene runs the strict backlog audit. — Evidence: [verification](.superpowers/sdd/2026-09-07-t1-6-skill-session-hygiene-artifact-closure/gate-3.md)
- [x] Built and installed artifacts exclude all repository-governance tooling. — Evidence: [verification](.superpowers/sdd/2026-09-07-t1-6-skill-session-hygiene-artifact-closure/gate-4.md)
- [x] All standard-library tests and independent review pass without changing
      release or publication authorization. — Evidence: [verification](.superpowers/sdd/2026-09-07-t1-6-skill-session-hygiene-artifact-closure/gate-5.md)

### T2.1 — Project repository-hygiene adapter and fresh artifact verification

- [x] A deterministic project hygiene adapter supplies xplane-fdau commands to
      canonical `gzs-repository-hygiene` and runs status, offline lock, backlog
      audit, quality, strict documentation, and pre-commit gates at full
      strength. — Evidence: [verification](.superpowers/sdd/2026-09-19-t2-1-repository-hygiene-artifact-verification/gate-1.md)
- [x] Every run builds one fresh wheel/sdist pair outside the checkout and
      validates exact metadata, members, payload bytes, and
      repository-governance exclusion. — Evidence: [verification](.superpowers/sdd/2026-09-19-t2-1-repository-hygiene-artifact-verification/gate-2.md)
- [x] Successful temporary artifacts are safely removed while failed artifacts
      are preserved at a reported exact path for diagnosis. — Evidence: [verification](.superpowers/sdd/2026-09-19-t2-1-repository-hygiene-artifact-verification/gate-3.md)
- [x] Routine hygiene performs no implicit network inquiry, repository
      mutation, or installed Python-version matrix and retains focused
      supporting skills. — Evidence: [verification](.superpowers/sdd/2026-09-19-t2-1-repository-hygiene-artifact-verification/gate-4.md)
- [x] All standard-library tests, current-repository integration, artifact
      checks, and independent review pass without changing release
      authorization. — Evidence: [verification](.superpowers/sdd/2026-09-19-t2-1-repository-hygiene-artifact-verification/gate-5.md)

### T2.2 — Governed dependency and toolchain refresh

- [x] Read-only human and JSON status discover the newest stable `uv`, supported Python
      matrix, locked graph, outdated releases, yanks, vulnerabilities, and constraints
      from official sources without mutation. — Evidence: [verification](.superpowers/sdd/2026-09-19-t2-2-dependency-toolchain-refresh/gate-1.md)
- [x] Apply pins the exact verified stable `uv`, aligns package metadata to
      `>=3.12,<3.15`, retains compatible ordinary development constraints, refreshes the
      complete lock, and fails closed on stale scope, incompatible resolution, or
      unexplained security findings. — Evidence: [verification](.superpowers/sdd/2026-09-19-t2-2-dependency-toolchain-refresh/gate-2.md)
- [x] Targeted `unittest`, full repo hygiene, Python 3.12-3.14 source and
      installed-wheel verification, and exact wheel/sdist inventory all pass. — Evidence: [verification](.superpowers/sdd/2026-09-19-t2-2-dependency-toolchain-refresh/gate-3.md)
- [x] Superpowers, X-Plane deployment, staging, commit, push, tag, publication, and
      release behavior is absent from the skill and implementation. — Evidence: [verification](.superpowers/sdd/2026-09-19-t2-2-dependency-toolchain-refresh/gate-4.md)

### T3.1 — Guarded Git synchronization adapter

- [ ] Dry-run and JSON reports deterministically expose branch, remote, scope,
      ahead/behind/divergence, actions, warnings, blockers, and expected state.
- [ ] Apply revalidates pinned state, performs reviewed auto-add, full hygiene,
      intentional commit, fast-forward pull or rebase of unpublished commits, an
      explicitly authorized ordinary push, and a fresh final fetch/alignment check.
- [ ] Detached, conflicting, stale, unexpected, missing-remote, failed-fetch,
      failed-hygiene, merge-head, published-history-rewrite, failed-push, and
      failed-alignment states fail closed without partial unsafe continuation.
- [ ] An explicitly authorized ordinary push finishes only after proof that local and
      remote are `ahead=0`, `behind=0`; no tag, publication, release, force,
      destructive-reset, or verification-bypass path exists.
- [ ] Temporary-repository tests, current-repository dry-run, complete quality gates,
      and independent review pass without changing release authorization.

## Release-gate dashboard

Release-gate readiness is derived from its prerequisites and evidence. A gate
is not a selectable implementation child.

| Gate | Outcome | Gate state | Prerequisites | Evidence |
| --- | --- | --- | --- | --- |
| `G1` | Canonical vertical-slice reconciliation | `waiting` | `C4.4`, `A1.9`, `R1.7`, `P1.6` | — |

## External consumer and downstream boundaries

Reusable FDM/FOQA mechanics are local `F1` work. Approved-program governance,
identity custody, corrective-action authority, protections, and regulatory
claims remain external and separately authorized; neither local analysis work
nor release gate `G1` confers them.

These boundaries are report-only. They have no local delivery status and cannot
be selected or mutated by xplane-fdau tooling.

| Boundary | Owner | xplane-fdau handoff condition |
| --- | --- | --- |
| `I1.0` | q4xpcc | Phase 24A specification and plan reconciliation may begin after `D1.3`. |
| `I1.1` | q4xpcc | Contract/fixture adoption may begin after `C4.4`. |
| `I1.2` | q4xpcc | Live XPLM acquisition adoption may begin after `A1.9`. |
| `I2.1` | xpwebapi adapter owner | Corroboration-adapter work may begin after `C4.4`. |
| `F2.1` | Authorized external organization | Program approval, identity custody, corrective-action authority, protections, and regulatory claims require separate organizational authority. |

## Backlog rules

1. Point Superpowers to this file at the start of a run.
2. Select one primary child slice with satisfied prerequisites.
3. A governing design may cover an ordered set of exact children; an
   implementation plan covers exactly one child.
4. A child needs an approved spec before `specified` and an approved plan before
   `planned`.
5. Plan tasks remain beneath the child; they do not become competing backlog
   items.
6. New requirements enter as a child or an explicit gate amendment, never an
   untracked plan expansion.
7. Gate counts and checkboxes change in the same commit as their evidence.
8. `verified` requires every child gate and independent review to pass.
9. Cross-cutting documentation may change during a run, but only the selected
   child may be claimed complete.
10. `released` requires separate authorization; no current item is authorized
   for release.
