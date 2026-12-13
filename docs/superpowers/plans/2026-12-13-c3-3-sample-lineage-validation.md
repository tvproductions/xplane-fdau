# C3.3 Raw and Sample Lineage Validation Implementation Plan

- **Governance:** active
- **Status:** completed
- **Date:** 2026-12-13
- **Roadmap child:** `C3.3`
- **Source specification:** `docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md`
- **Approval:** 2026-12-13 — Jeff / tvproductions approved the full plan and direct execution in chat.
- **Completion evidence:** `.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/completion.md`

> **For agentic workers:** Use `superpowers:subagent-driven-development` or
> `superpowers:executing-plans` after plan approval and execution-method
> selection. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal** — Validate canonical samples against their exact catalog definitions
and the complete observation and parent sample evidence supplied by the caller.

**Architecture** — Acquisition owns two pure validators over the existing
immutable version-1 records. Resolve each selected definition and record pin,
validate the evidence against its binding, and traverse derivation edges in
the supplied sample closure. Reuse the binding compatibility checks and exact
nanosecond difference helper.

**Tech stack** — Python 3.12.16, uv 0.13.6, standard library at runtime,
`unittest`, Ruff, ty, and MkDocs.

**Spec** — [Approved canonical sample contract](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#measurement-sample),
[public API and errors](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#public-api-and-errors),
[core scope amendment](../../architecture/xplane_fdau_core_scope_amendment.md),
[roadmap](https://github.com/tvproductions/xplane-fdau/blob/5a3fd575ce09d1a8a4e8d89a76f4adbdf07b2657/ROADMAP.md#c3--canonical-evidence-record-epic),
and [C3.3 backlog gates](https://github.com/tvproductions/xplane-fdau/blob/5a3fd575ce09d1a8a4e8d89a76f4adbdf07b2657/BACKLOG.md#c33--rawsample-lineage-and-cross-contract-validation).

## Planning baseline and release scope

Planning starts from `5a3fd575ce09d1a8a4e8d89a76f4adbdf07b2657` on `main`.
The December 13 remote query matched that revision and returned no tags or
GitHub releases. The handoff records the same-day PyPI check. The guarded
backlog edit clears C3.2's completed selection and the strict audit reports
`write_plan C3.3`. C3.3 remains `specified` at 0/4 gates.

The [selected release record](https://github.com/tvproductions/xplane-fdau/blob/5a3fd575ce09d1a8a4e8d89a76f4adbdf07b2657/BACKLOG.md#selected-first-release-scope-and-version-decision--2026-11-22)
sets the initial unpublished target at `0.1.0` with no published baseline.
Project metadata, runtime, lockfile and changelog agree. This adds validators
for the existing version-1 wire shape, with no published consumer migration.
M0, B1.1 and C1.1–C3.2 are verified. C3.3–C4.4 remain in this release.
Acquisition, recording/replay and native projection with G1 have later bundles.
Standards, FDM/FOQA, external adoption and T3.1 are outside the selected scope.
C4.4, Python 3.12 source and installed evidence, applicable STRICT acceptance,
and a separate publication decision govern the first release.

## Global constraints

- Keep raw and sample constructors, loaders, canonical bytes, hashes and
  schemas at their existing version-1 behavior. Validation takes owned models
  and operates on caller-supplied catalogs and evidence without mutation, I/O,
  payload retrieval, algorithm execution, or a registry.
- C3.4–C3.5 own frame construction, ordering and frame-local session, stream,
  epoch and timing checks. C4.3 owns general model dispatch and `record_ref`.
  A1.4 owns transform execution. A1 continuity work corroborates producer
  assertions about stream history. Keep the package root version-only.
- Use `ContractShapeError` for wrong argument/model types and
  `ContractValidationError` for semantic and pinned-reference failures.
  Errors identify the record family, UUID when recoverable, and RFC 6901
  pointer. Use `<memory>` and no line or column for these operations. Follow
  argument and semantic order with increasing array indices and report the
  first failure. Omit raw values, payload contents and algorithm parameters
  from diagnostics.
- Use the existing exact model types and omission sentinel. Compare
  normalized integers and binary64 values in their declared domains. Use
  `difference_clock_readings_ns` for exact elapsed time and keep sample
  evaluation identity independent of the sample producer identity.

## Review focus

1. **Failure precedence.** A late input with `reject` wins over an earlier
   absent-normalization disposition. A degraded absent input can contribute
   two conditions. A mismatched primary cannot support a succeeded direct
   sample under `accept_flagged`. Task 2 tests the authorized transformed
   case as well. Jeff approved this distinction in plan review.
2. **Exact time.** The primary can have an exact age of zero and a companion
   can make the sample stale. Cross-domain anchors cannot establish age.
   A shared domain ID requires identical clock declarations, including
   resolution. Jeff approved the exact-match rule in plan review. Task 2
   tests it alongside equal thresholds, fractional nanoseconds and overflow.
3. **Applicability.** An explicit mismatch requires `not_applicable` even
   when another required selector is missing. Missing context alone requires
   `unknown`. Task 2 pins both outcomes and rejection of conflicting context
   across consumed observations. Jeff approved this precedence in plan review.
4. **Closure identity and traversal.** Preserve all pins and algorithm input
   order. Test a back edge using a controlled graph of resolved edges because
   constructing genuine mutually self-hashed records would require circular
   SHA-256 preimages. Test real record pins and a deep chain separately in Task 3.
5. **Catalog boundaries.** Validate the selected binding against the selected
   measurement with the existing C2.4 rules, including failure policies for
   conditions the sample did not encounter. Whole-catalog compatibility is
   checked by `validate_binding_catalog`. Jeff approved this boundary in plan
   review. Tasks 1 and 3 pin both behaviors and preserve C2.4 diagnostics.

## Task 1 — Resolve exact definitions and validate normalized evidence

**Files** — Edit `src/xplane_fdau/bindings/validation.py`. Create
`src/xplane_fdau/acquisition/_sample_catalog.py`,
`tests/sample_validation_support.py`, and `tests/test_sample_catalog_validation.py`.

**Interfaces** — Index definitions by `(definition_id, definition_revision)`.
In `bindings.validation`, extract `_validate_binding_compatibility(binding:
SourceBindingDefinition, measurement: MeasurementDefinition, *, path: str)
-> None` after the existing reference resolution. In `_sample_catalog.py`,
`_validate_sample_catalog(sample: MeasurementSample, measurement: MeasurementDefinition,
binding: SourceBindingDefinition, *, path: str) -> None` consumes the exact
resolved pair and checks its declarations and the sample's catalog-dependent
claims. Task 3 owns building the indexes and resolving the sample references.

- [x] Build `tests/sample_validation_support.py` using the existing binding,
  catalog, and sample fixture builders. Replace placeholder hashes with pins
  from constructed definitions and records. Use `dataclasses.replace` for
  intentional one-field differences and keep all data synthetic. Test
  `_validate_sample_catalog` first with a direct real-valued sample, both
  scalar and array representations, and a fully transformed sample.
- [x] Write exact-pointer tests for the binding naming another measurement
  revision, an incompatible selected source/final transform, unapproved
  validity or quality, and wrong normalized representation, element kind,
  fixed/variable shape or unit. Reject a fresh sample at `/binding_ref` when
  its binding accepts stale evidence and its measurement excludes `stale`
  from `allowed_quality`. Check variable length `0` when allowed and
  direct and transformed byte payloads, including each rejected media type
  and storage role. Test normalized enumeration scalar and array values
  against known, explicitly unknown, reserved and undeclared member codes.
- [x] Test inclusive min/max and the first offending scalar or array element,
  including an integer above `2**53` and a real immediately beyond a bound.
  A preserved out-of-range value requires `out_of_declared_range` and
  non-valid status. Reject the flag for an in-range value. `saturated`
  requires an element exactly at a declared bound. Test missing bounds,
  interior values and a valid boundary value without a saturation assertion.
- [x] Test applied transform pairs in declared order, including a repeated
  algorithm with distinct step IDs and typed parameters, different algorithm
  revision/hash, and a changed parameter value. Success requires the full
  list. Failed normalization requires the exact completed prefix before
  a declared failed step, including empty when the first step fails. Other
  absent normalizations and direct bindings have no applied steps. Compare
  algorithm declarations exactly, including canonical parameter types.
- [x] Run `uv run --locked --all-groups python -m unittest tests.test_sample_catalog_validation -v`
  and observe missing validation, then the intended individual failures.
- [x] Implement the two helpers. Retain C2.4's existing path, validation
  order and first-error behavior at `validate_binding_catalog`. Translate a
  selected binding compatibility error into sample context at `/binding_ref`
  with the declaration detail. Compare the binding's measurement pin with the
  resolved sample measurement before applying compatibility checks. Use the
  sample paths `/validity`, `/quality/{i}`, `/normalization/value`,
  `/normalization/unit`, `/normalization/payload`, and `/applied_transforms`
  with the relevant leaf/index when known.
- [x] Rerun the RED command with `tests.test_binding_catalog_validation` and
  `tests.test_measurement_sample`. Run the focused static commands below, then
  commit the four task paths as `feat: validate sample catalog declarations`.

## Task 2 — Resolve raw evidence and corroborate input conditions

**Files** — Create `src/xplane_fdau/acquisition/_sample_lineage.py`,
`src/xplane_fdau/acquisition/_sample_evidence.py`, and
`tests/test_sample_lineage.py`. Extend `tests/sample_validation_support.py`.

**Interfaces** — `_resolve_observation_lineage(sample: MeasurementSample,
binding: SourceBindingDefinition, observations: Mapping[str, RawObservation],
*, path: str) -> tuple[tuple[str, RawObservation], ...]` yields matched input
IDs and records in lineage order. `_validate_sample_evidence(sample:
MeasurementSample, measurement: MeasurementDefinition, binding:
SourceBindingDefinition, lineage: tuple[tuple[str, RawObservation], ...],
*, path: str) -> None` validates timing, applicability, condition quality,
and the permitted normalization outcome.

- [x] Test inline and pinned observation equivalents. Reference lookup uses
  UUID first, then family, version and hash. Test absent target and changed
  hash at `/observation_lineage/{i}/observation_ref` and its `/content_hash`
  leaf. Use the inline `/observation` and reference `/observation_ref`
  branches for errors attributable to the resolved evidence, with only
  existing wire properties in the pointer. Index zero is `binding.primary`.
  Test required dependencies in declaration order including explicit absence,
  optional subsequences with skipped middle entries, and present companions
  in companion order. Reject missing required, unbound, reordered, repeated
  source, wrong provider/adapter version, resource kind, ID and index/slice.
- [x] Test observed-versus-declared representation, element representation
  and shape for scalar, fixed and variable inputs. Observed mismatch provides
  `type_mismatch` evidence even when a provider reports `ok`. A `type_mismatch`
  claim requires a demonstrated mismatch. Compare source payload media type
  and storage role against that input's `declared_payload`; a payload without
  a referenced-byte declaration fails before membership checks. Vary byte
  length, digest and retention status to show that they serve as evidence.
- [x] Test same-domain primary age `0`, `fresh_for_ns`, the interval above
  `fresh_for_ns` through `stale_after_ns`, and one nanosecond above the stale
  threshold. Cover inline and referenced primary, dependency and companion
  staleness, and fresh-only and stale-only definitions. Reject missing or
  wrong primary age, negative elapsed time, fraction and overflow. Reject
  different clock declarations carrying the same domain ID at the lineage
  entry before age calculation. Cover a unit mismatch and a resolution-only
  mismatch with both clocks in nanoseconds and advertised resolutions `1`
  and `100`. Identical clock declarations permit an exact age even when the
  sample and observation producers differ. Different domains preclude exact
  age even with anchors. When `fresh_for_ns` applies, a cross-domain primary
  prevents `valid` and can remain age-absent while a same-domain companion
  proves staleness.
- [x] Test applicability against the primary observation's context. Use
  required selectors `test.aircraft=A` and `test.sim_version=12`. With both
  matching, ordinary validity rules apply. With aircraft `A` and no version,
  require `unknown`, even if a companion reports version `12`. With aircraft
  `B` and no version, require `not_applicable` with absent reason
  `not_applicable` and empty quality. Reject `unknown` in that mixed case.
  Repeat the exclusion with the other selector present and matching. Reject
  `not_applicable` when every selector matches, selectors are empty, or the
  only evidence is a missing selector. Check unrelated extra context and a
  later consumed observation disagreeing with the primary on a shared class.
  That conflict fails even when the primary already establishes exclusion.
- [x] Exercise all policy dispositions. Use a table with each of the six
  conditions, a provider-degraded absent observation with two conditions,
  and multiple ordered inputs. Assert global `reject` even after an earlier
  blocking input. With no rejection, assert the first blocked input's ID,
  condition and disposition-specific absent reason. All-flagged input may
  proceed with usable evidence only. Check missing and uncorroborated
  condition flags and valid/invalid/unknown authorization. Leave structurally
  valid producer-only flags to the existing local checks plus catalog rules.
- [x] Declare a fixed array of length `4` and supply a length-`3` primary
  observation. With `type_mismatch=accept_flagged`, reject a direct binding's
  succeeded normalization at the primary lineage entry, even when its claimed
  output length is `4`. Accept the same evidence with an exact declared and
  applied transform to length `4`, a conforming length-`4` output, the
  `type_mismatch` flag, and `invalid` or `unknown` validity. With the direct
  binding and `accept_raw_only`, accept the reported mismatch and an absent
  normalization naming `binding.primary` and `type_mismatch`. A mismatch on a
  companion follows its ordinary failure disposition.
- [x] Run `uv run --locked --all-groups python -m unittest tests.test_sample_lineage -v`
  and observe missing helpers and the intended evidence failures.
- [x] Implement ordered source matching using the binding's unique source
  identity tuple to find candidate declarations, then compare exact provider
  and adapter identities and source fields. Derive conditions in lineage order
  and within each input in this order: `unavailable`, `orphaned`, `read_error`,
  `type_mismatch`, `provider_degraded`, `stale`. Compute exact elapsed time for
  every same-domain input. Compare only the primary age against the sample's
  persisted age claim. Check for `reject` across all inputs before choosing
  `accept_raw_only` or `accept_without_value`. For an otherwise permitted
  success, fail if the primary has `type_mismatch` and the binding has no
  transforms. Require every derived flag and corroborate every closure-derived
  input flag. Use `/freshness_age_ns` for a primary age claim,
  the lineage entry for unusable or conflicting input evidence, and
  `/normalization/{reason,input_id,condition}` for the respective wrong claim.
- [x] Rerun the RED command plus `tests.test_contract_timing`,
  `tests.test_measurement_quality`, `tests.test_raw_observation`, and
  `tests.test_sample_catalog_validation`. Run the focused static commands,
  then commit the four task paths as `feat: resolve and validate sample observation lineage`.

## Task 3 — Publish the pure sample and closure validators

**Files** — Create `src/xplane_fdau/acquisition/validation.py` and
`tests/test_sample_closure_validation.py`. Edit `src/xplane_fdau/acquisition/__init__.py`
and `tests/test_public_api.py`.

**Interfaces** — Export these two operations from `acquisition.validation`
and append them in this order to `acquisition.__all__`.

```python
def validate_sample(
    sample: MeasurementSample,
    measurement_catalog: MeasurementCatalog,
    binding_catalog: SourceBindingCatalog,
    *,
    observations: tuple[RawObservation, ...] = (),
    parent_samples: tuple[MeasurementSample, ...] = (),
) -> None: ...

def validate_sample_closure(
    samples: tuple[MeasurementSample, ...],
    observations: tuple[RawObservation, ...],
    measurement_catalog: MeasurementCatalog,
    binding_catalog: SourceBindingCatalog,
) -> None: ...
```

- [x] Test the public imports, return `None`, defaults and exact owned
  argument types. Test duplicate observation and sample UUIDs even when
  unreferenced or carrying different digests. Pin the later input index and
  its identity leaf. Test missing definition ID/revision independently from
  stale hashes at `/measurement_ref` or `/binding_ref` and their
  `/definition_hash` leaves. Include two compatible binding revisions. Add an
  unused binding that pins a missing measurement. Assert that the sample using
  a compatible binding passes and `validate_binding_catalog` rejects the unused
  binding at its `/definitions/{i}/measurement_ref` pointer.
- [x] Exercise Task 2's length-mismatch pair through `validate_sample` to
  prove that the direct failure and declared-transform success hold at the
  public entry point.
- [x] Test direct and algorithm-derived samples. Preserve nonlexical input
  order and verify real UUID/family/version/hash pins. Test missing parents,
  stale pins, absent parent normalization, a shared ancestor, and parents
  whose own lineage has a failure. Add a successfully normalized parent with
  an incompatible measurement and binding pair. The standalone child check
  accepts that exact parent pin. The closure check fails at the parent's
  `/samples/{i}/binding_ref` pointer because it checks every supplied sample.
  Assert `/derivation/inputs/{i}/sample_ref`
  and the relevant leaf for pin errors. Prefix closure sample errors with
  `/samples/{i}` using the original input index. Preserve UUID/family context.
- [x] Test iterative depth-first traversal of a chain longer than Python's
  default recursion limit and a back edge at a known input index. Test the
  cycle with resolved adjacency data at the private walk boundary and use
  real immutable records for public pin and acyclic closure tests. Check
  that shared-parent edges do not report false cycles. Pin first-error order
  with two sample failures and with two parent-reference failures.
- [x] Run `uv run --locked --all-groups python -m unittest tests.test_sample_closure_validation tests.test_public_api -v`
  and observe the missing API and the intended closure failures.
- [x] Build exact definition and record indexes once per operation. Resolve one
  sample through Tasks 1–2 and capture successful parent edges in declared
  input order. Visit closure samples in canonical sample order using the
  measurement ID/revision, binding ID/revision, sequence and sample UUID.
  Preserve the caller's original tuple indices for diagnostics and accept a
  differently ordered input tuple. Walk the resolved adjacency with an
  explicit stack and distinguish active and completed nodes. Report the edge
  that reaches an active node, with its original derivation input index. Keep
  all resolution within the finite arguments.
- [x] Rerun the RED suites plus both helper suites, `tests.test_measurement_sample_io`
  and `tests.test_binding_catalog_validation`. Run the focused static commands,
  then commit the four task paths as `feat: validate canonical sample closures`.

## Task 4 — Document the validation boundary and prove installed imports

**Files** — Edit `docs/reference/measurement-samples.md`,
`tools/installed_smoke.py`, `tests/test_documentation.py`, and
`tests/test_installed_smoke.py`.

- [x] Add an executable guide check and installed-smoke checks that require
  success with exact catalog/record pins and fail if an invalid record pin
  or stale age is accepted. Include a validation closure using public types
  and two samples with one pinned parent. Assert that loading and validating
  are separate calls to the API and that failed validation has sample context.
- [x] Run `uv run --locked --all-groups python -m unittest tests.test_documentation tests.test_installed_smoke -v`
  and observe that the guide and new smoke are missing.
- [x] Extend the existing measurement sample guide with a synthetic example
  for each validator. Explain when exact host age is available and how
  validation interprets stale evidence. Add `smoke_sample_validation() -> None`
  and call it from `tools/installed_smoke.py:smoke`. Use public imports,
  constructed synthetic catalog definitions and exact reference pins. Verify
  a valid referenced closure, a rejected stale pin and a rejected age claim.
- [x] Rerun the RED suites and `tests.test_public_api`. Run
  `uv run --locked --all-groups mkdocs build --strict` and
  `uv run --locked --all-groups python tools/quality.py docs`, followed by the
  focused static commands. Commit the four task paths as
  `docs: explain and verify installed sample lineage validation`.

## Execution and acceptance evidence

- [x] After approval and execution-method selection, create the temporary
  feature worktree from the verified baseline and use the backlog adapter to
  register the approved plan, select C3.3 and start delivery. Review each
  guarded mutation and apply it with the original target digest. Run
  `uv run --locked --all-groups ruff check <changed-python-paths>`,
  `uv run --locked --all-groups ruff format --check <changed-python-paths>`, and
  `uv run --locked --all-groups ty check` at the indicated task checkpoints.
  Confirm RED for the expected reason, GREEN on the exact task tests, and
  commit with hooks enabled.
- [x] Independently review the complete branch and resolve load-bearing
  findings test-first. Verify the new public module's installed import
  direction and keep the existing native FDR behavior covered.
- [x] Run the full offline hygiene gate once at stable closeout for the changed
  package inventory. Use
  `uv run --offline --frozen --all-groups python .codex/skills/hygiene/scripts/hygiene.py`.
  It supplies the full routine gate and exact artifact validation. Retain or
  rebuild a fresh wheel/sdist pair outside the checkout. If rebuilding, run
  `uv build --offline --no-sources --out-dir <external-dist>`,
  `uv run --offline --frozen --all-groups twine check --strict <wheel> <sdist>`,
  and `uv run --offline --frozen --all-groups python tools/release.py check-dist <external-dist>`.
  Record both SHA-256 digests and the candidate revision.
- [x] Create a fresh external environment with `uv venv --offline --python 3.12.16 <external-venv>`.
  Install the verified wheel with `uv pip install --offline --no-deps --python <external-python> <wheel>`.
  From outside the checkout run `<external-python> <absolute-tools/installed_smoke.py> 0.1.0`.
  Require installed import origin, new lineage smoke and existing native smoke.
  Preserve exact evidence and record the four gate receipts, review disposition
  and release bundle progress.

Follow the approved integration choice and
the repository's exact fast-forward verification path when applicable.

| C3.3 gate | Executable evidence |
| --- | --- |
| 1. Every consumed observation is inline or resolved by immutable reference | Task 2 exact pin, complete source coverage and order tests; Task 4 installed positive and negative cases |
| 2. Algorithm input order is intact and the supplied graph is cycle-free | Task 3 ordered pins, real shared-parent graph, deep chain and controlled back edge |
| 3. Catalog-resolved representation, unit, payload, range, binding, status and quality pass | Tasks 1–2 declaration, value, status, applicability and authorization tables; Task 3 public entry points |
| 4. Missing, mismatched and stale lineage fails with exact context | Tasks 2–3 missing targets, wrong pins and timing boundaries with paths and identities; Task 4 installed pin and age failures |

## Plan audit

| Intent to scope | Verdict | Evidence |
| --- | --- | --- |
| Preserve exact evidence lineage and ordered dependencies | Aligned | [Canonical measurement sample contract](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#measurement-sample). BACKLOG lines 330–337 |
| Corroborate sample interpretation against definitions and evidence | Aligned | Canonical design sections on measurement catalogs, source bindings, validity and quality, and [measurement samples](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#measurement-sample). BACKLOG lines 335–337 |
| Keep validation pure and preserve delivered wire and execution boundaries | Aligned | [Canonical measurement sample contract](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#measurement-sample), [public API and errors](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#public-api-and-errors), and completed C3.2 plan lines 23–27 |

| Scope to plan | Verdict | Evidence |
| --- | --- | --- |
| Exact catalog and normalized value checks | Aligned | Task 1 and Task 3 public catalog resolution |
| Raw completeness, timing and disposition precedence | Aligned | Task 2 and Task 4 installed evidence |
| Ordered, bounded derivation closure and contextual errors | Aligned | Task 3 pin, cycle, deep-chain and first-error cases |
| Wire compatibility, installed API and release gate accounting | Aligned | Global constraints, Task 4 and the acceptance table |

**Verdict** — PASS for plan alignment. The applicability, same-ID clock
conflict, selected-catalog and closure diagnostic choices are visible in the
review focus and task tests. The completion evidence above records delivery.
