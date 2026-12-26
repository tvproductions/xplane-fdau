# C3.5 Frame closure, canonical ordering, and validation implementation plan

- **Governance:** active
- **Status:** completed
- **Date:** 2026-12-26
- **Roadmap child:** `C3.5`
- **Source specification:** `docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md`
- **Approval:** 2026-12-26 — Jeff approved the revised plan in chat. Direct execution with independent review.
- **Completion evidence:** `.superpowers/sdd/2026-12-26-c3-5-frame-closure-validation/completion.md`

> **For agentic workers:** After approval, use `superpowers:subagent-driven-development` or `superpowers:executing-plans` as selected. Track steps with checkboxes.

**Goal:** Let a caller prove that a complete measurement frame is internally consistent with its acquisition instant and the two supplied catalogs.

**Architecture:** Add a pure `validate_frame` entry point in acquisition. Build lookup indexes without raising member errors, then combine frame checks with C3.3 evidence validation for each sample in canonical order. Check the derivation graph and walk every observation in arrival order, including unused records. The C3.4 constructor and loader retain their record-local checks.

**Tech stack:** Managed Python 3.12.16, uv 0.14.0, standard library, `unittest`, Ruff and ty.

**Spec:** [Approved frame design](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#measurement-frame), [API and errors](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#public-api-and-errors), [C3.5 gates](https://github.com/tvproductions/xplane-fdau/blob/914845ac4aeb2b7efa7e4b2458d2715fc9823c72/BACKLOG.md#c35--frame-closure-canonical-ordering-and-validation) and [scope amendment](../../architecture/xplane_fdau_core_scope_amendment.md).

## Global constraints

- Cover C3.5 only. Preserve version 1, existing constructor and loader precedence, canonical bytes, hashes, schemas and sample APIs.
- Keep the runtime pure Python 3.12 and standard-library-only. Validation uses only the supplied immutable values. Preserve observation arrival order, sample order and derivation input order.
- Use exact integer nanoseconds and RFC 6901 pointers. Report the first failure with family and identity, without fabricated source coordinates or payload text.
- Use the existing catalog and closure logic. Keep acquisition orchestration, storage, simulator I/O and the C4 inventory and conformance work outside this change.

## Release scope and starting state

At `914845a` on December 26 the remote has no tags or GitHub releases. The [selected bundle](https://github.com/tvproductions/xplane-fdau/blob/914845ac4aeb2b7efa7e4b2458d2715fc9823c72/BACKLOG.md#selected-first-release-scope-and-version-decision--2026-11-22) takes the unpublished baseline to **0.1.0**. M0, B1.1 and C1.1–C3.4 are verified. Five children remain through C4.4. This additive validator fits the existing wire contract. Metadata, runtime, lock and unreleased changelog agree on `0.1.0`.

After verification reconcile C3.5 and the four remaining C4 children in that record. Acquisition, recording/replay and projection with G1 belong to later bundles. C4.4, independent review, Python 3.12 source and installed evidence, applicable STRICT acceptance and separate publication approval govern the first release.

## File map

| Paths | Responsibility |
| --- | --- |
| `src/xplane_fdau/acquisition/validation.py`, `src/xplane_fdau/acquisition/__init__.py` | Public validator, argument checks, canonical sample traversal and shared closure helpers and exports |
| `src/xplane_fdau/acquisition/_frame_closure.py` (new) | Per-member identity, scope and acquisition compatibility |
| `src/xplane_fdau/acquisition/_frame_timing.py` (new) | Receipt comparison and exact UTC intervals |
| `tests/frame_validation_support.py`, `tests/test_frame_validation.py`, `tests/test_frame_timing.py` (new) | Catalog-backed frames, closure and time vectors |
| `tests/test_public_api.py`, `tools/installed_smoke.py`, `tests/test_installed_smoke.py`, `CHANGELOG.md` | Exports, installed behavior, module inventory and unreleased entry |

## Review focus

1. Different sample UUIDs can conceal the same measurement, binding and sequence. Reject the second tuple while allowing another binding.
2. A known observation UUID can carry a stale hash. Preserve the failing pin's full path through closure validation.
3. An unused observation can belong to a different epoch or arrive late. Check every arrival without sorting it.
4. Two clocks can share an ID and disagree on resolution. Compare complete declarations before comparing readings.
5. A one-nanosecond gap can vanish under rounding. Accept touching intervals and reject every endpoint outside years 0001–9999.

---

## Task 1 — Validate membership, scope and reference closure

**Files:** Create `src/xplane_fdau/acquisition/_frame_closure.py`, `tests/frame_validation_support.py` and `tests/test_frame_validation.py`. Modify `src/xplane_fdau/acquisition/validation.py`, `src/xplane_fdau/acquisition/__init__.py`, `tests/test_public_api.py` and the module list in `tests/test_installed_smoke.py`.

**Interfaces:** Export the same function object from `acquisition.validation` and `acquisition`, last after `validate_sample_closure`. Keep the package root unchanged.

```python
def validate_frame(
    frame: MeasurementFrame,
    measurement_catalog: MeasurementCatalog,
    binding_catalog: SourceBindingCatalog,
) -> None:
    ...
```

- [x] **Build one valid closure.** Add `frame_case() -> tuple[MeasurementFrame, MeasurementCatalog, SourceBindingCatalog]` in the support file. Follow `tests/test_sample_closure_validation.py` for `measurement(unit=unit())`, `compatible`, and the two catalog factories. Use `observation(binding.source)`, `pinned_sample` and `referenced(raw)` for exactly pinned reference lineage. Override the frame arguments from `tests/measurement_frame_support.py` with the raw member's producer, scope and receipt clock/reading, the single sample and observation. Remove `acquisition_utc` and `acquisition_anchor` from `frame_args()` together. Set the sample session, stream and epoch explicitly from the observation. Use `record_pin` and `replace` to regenerate `ObservationLineage` and `DerivationInput` pins from the innermost record out. Rebuild pins after changing valid evidence, except when testing a stale pin.
- [x] **Test the public boundary.** Extend the exact export lists and add `test_frame_arguments` with a valid return of `None`, empty frame, and wrong model at each position. Expect `ContractShapeError` at `/frame`, `/measurement_catalog` and `/binding_catalog` in argument order, with the frame family and its ID when available. Assert `source == "<memory>"`, absent line and column, exact path, family and identity in a shared assertion for failure cases.
- [x] **Test identity and order.** In `test_frame_unique_members`, use two ascending UUIDs with identical references and sequence, then one UUID with increasing sequences, then a repeated observation UUID with altered sequence. Expect `ContractValidationError` at `/samples/1/sequence`, `/samples/1/sample_id` and `/observations/1/observation_id` respectively. Include an identical repeated sample and an identical repeated observation. Keep the two UUID sets independent. Give the first and second samples different sequences when exercising the duplicate UUID alone. In `test_corroborating_bindings`, use two compatible bindings with IDs `test.a` and `test.b`, one measurement and the same sequence. Pin each separately, supply the matching catalog and expect success. Reverse the pair and require construction to fail at `/samples/1`. Rerun `test_rehashed_frames_reject_descending_samples_inline_evidence_and_missing_ids` in C3.4.
- [x] **Test scope.** In `test_frame_member_context`, change each of `session_id`, `stream_id`, `epoch_id` separately on a sample and on an unreferenced second observation. Assert `/samples/0/{field}` and `/observations/1/{field}`. Change clock resolution alone and reading value alone, expecting `/samples/0/evaluation_clock` and `/samples/0/evaluation_reading`. Test a different sample producer, noncontiguous family sequences, reversed observation UUIDs, equal provider values under distinct IDs and unused arrivals as valid. Compare the original tuples and canonical bytes before and after validation.
- [x] **Test exact pins.** In `test_frame_exact_pins`, change only the observation reference hash and expect `/samples/0/observation_lineage/0/observation_ref/content_hash`. Use `replace(pin, content_hash="0" * 64)` on the observation pin and retain its UUID. Check a stale binding hash at `/samples/0/binding_ref/definition_hash` and an incorrect age at `/samples/0/freshness_age_ns`. Assert the sample family and ID on each delegated failure.
- [x] **Test a forward parent reference.** In `test_frame_derived_parent`, take `base = frame.samples[0]` from `frame_case()`. Use `uid` from `tests/raw_observation_support.py` and `derived` from `tests/test_sample_closure_validation.py`. Bind `catalogs` to the measurement and binding catalogs in that order. Build the final parent before creating the child pin.

  ```python
  parent = replace(base, sample_id=uid(71), sequence=1)
  child = derived(replace(base, sample_id=uid(70), sequence=0), parent)
  self.assertIsNone(validate_frame(replace(frame, samples=(child, parent)), *catalogs))
  ```

  Omitting the parent must fail at `/samples/0/derivation/inputs/0/sample_ref`. Substituting `replace(parent, sequence=2)` with the original child must fail at the same pointer plus `/content_hash`. Both errors identify the child. Next change the parent's binding hash, regenerate the child from that parent and require `/samples/1/binding_ref/definition_hash` with the parent's identity. Retain C3.3's iterative cycle, closing-edge and deep-graph tests.
- [x] **Test competing failures.** In `test_first_failure_follows_sample_order`, give the canonical child a stale observation hash. Pair it separately with a parent whose session differs and an unreferenced observation at index 1 whose epoch differs. Rebuild the child's parent pin for the changed parent. In both cases require `/samples/0/observation_lineage/0/observation_ref/content_hash`, the child family and `uid(70)`. With the stale pin repaired, assert the individual frame errors at `/samples/1/session_id` and `/observations/1/epoch_id` with the frame's identity. Repeat with the same raw observation at both indices. The stale pin still wins, and repairing it exposes `/observations/1/observation_id` with frame context. Confirm that an earlier sample scope error also precedes a later pin error.
- [x] **Confirm red.** Run `uv run --locked --all-groups python -m unittest tests.test_frame_validation tests.test_public_api tests.test_measurement_frame tests.test_measurement_frame_io -v`. Verify the missing validator and export cause failure. Confirm the existing C3.4 ordering controls pass.
- [x] **Prepare the lookup indexes.** In `validation.py` check the three arguments in signature order, using frame context. Cover two invalid arguments together. Reuse `_definition_index` for the catalogs. Build frame-local UUID maps for all samples and observations with `setdefault`, preserving the first occurrence for forward references. Defer duplicate diagnostics until the repeated member's turn. Keep the standalone sample APIs' eager `_record_index` checks and sorting intact.
- [x] **Validate one sample at a time.** In `_frame_closure.py` define `_validate_frame_sample(frame: MeasurementFrame, sample: MeasurementSample, index: int, seen_ids: set[str], seen_keys: set[tuple[DefinitionRef, DefinitionRef, int]]) -> None`. Check UUID, session, stream, epoch, uniqueness of `(measurement_ref, binding_ref, sequence)`, evaluation clock and reading in that order. Use `/samples/{i}/sample_id` and `/samples/{i}/sequence` for the repeated UUID and tuple. Attribute frame rules to the frame family and ID. Keep the adjacent `_sample_order` check in `validation.py` and report a descending index at `/samples/{i}`. Preserve C3.4's constructor and wire checks.
- [x] **Resolve each sample before advancing.** In `validate_frame`, enumerate `frame.samples` in place. At each original index perform the member and order checks, then immediately call `_validate_one(sample, measurements, bindings, observations, parents, path=f"/samples/{i}")` with the complete maps. Preserve the sample family, ID and original pointer on delegated failures. Record each validated node as `(i, sample)` and its returned parent edges in insertion order. After all samples pass, call `_check_derivation_cycles(nodes, edges)` once. Keep the standalone closure's public signature and diagnostic order. Use C3.3's existing helpers directly to avoid a second validation pass.
- [x] **Check every arrival.** In `_frame_closure.py` define `_validate_frame_observations(frame: MeasurementFrame) -> None`. Call it after sample and graph validation. Use an independent UUID set and walk the original tuple once. Reject the second occurrence at `/observations/{j}/observation_id`, then check session, stream and epoch at that index before advancing. Keep frame context on these errors. Add the module to the installed inventory. Preserve C3.4's rejection of inline lineage, unknown observation IDs and incorrect family/version during construction and load.
- [x] **Confirm green.** Run `uv run --locked --all-groups python -m unittest tests.test_frame_validation tests.test_public_api tests.test_measurement_frame tests.test_measurement_frame_io tests.test_sample_closure_validation tests.test_sample_lineage tests.test_installed_smoke -v`. Require all tests to pass, including canonical diagnostics and unchanged arrival order. Run the focused static checks below. Stage the listed Task 1 paths and commit `feat: validate frame members and resolve their evidence closure`.

## Task 2 — Compare receipt and acquisition instants exactly

**Files:** Create `src/xplane_fdau/acquisition/_frame_timing.py` and `tests/test_frame_timing.py`. Modify `src/xplane_fdau/acquisition/_frame_closure.py`, `tests/frame_validation_support.py` and `tests/test_installed_smoke.py`.

**Interfaces:** Use Task 1's `frame_case` and public validator. Add `_validate_receipt(frame: MeasurementFrame, raw: RawObservation, index: int) -> None` and `_interval(frame: MeasurementFrame, anchor: ClockAnchor, *, path: str) -> tuple[int, int]` in the new private module.

- [x] **Test direct comparison.** Add `test_receipt_order` with an unreferenced observation at acquisition minus one, equal, and plus one clock unit. Set the acquisition reading to 10 and use readings 9, 10 and 11. Keep the referenced observation at 10 and its pinned age at zero. Reject only the last at `/observations/1/timing/receipt_reading`. Reject a conflicting declaration with the same domain ID at `/observations/1/timing/receipt_clock`. Cover two independent cases, a one-tick gap with a one-third-nanosecond period and nanosecond readings at opposite Int64 extremes using an observation-only frame. Ordering must work without computing a nanosecond age. Retain sample-specific age checks for referenced observations.
- [x] **Test referenced fractional age.** In `test_fractional_tick_reference_context`, use one shared clock with `unit="tick"` and `tick_period={"numerator_ns": 1, "denominator": 3}`. Set the receipt to 9 and both acquisition and evaluation to 10. Rebuild the raw timing first, then validate the observation-only frame successfully. Then insert the sample with a regenerated `referenced(raw)` pin and set `freshness_age_ns=_OMITTED` using the sentinel from `contracts.values`. Require `ContractValidationError` at `/samples/0/observation_lineage/0/observation_ref` with the sample family and ID. C3.3's `_age` rejects the fractional difference at the pin before checking the freshness claim. Repeat at receipt 7 with a rebuilt pin and age 1 ns for success. For each case put the same domain on the receipt, evaluation and acquisition clocks and keep the acquisition and evaluation readings identical.
- [x] **Test timing precedence.** In `test_stale_pin_precedes_late_arrival`, pair the stale hash from Task 1 with an unreferenced observation at index 1 one nanosecond after acquisition on the default clock. Expect the sample's `/samples/0/observation_lineage/0/observation_ref/content_hash` first. Repair only the hash and require the frame's `/observations/1/timing/receipt_reading` error.
- [x] **Test exact correlations.** In `test_foreign_receipt_requires_anchors`, change the receipt domain UUID and reading together, use anchors at the exact local readings, and omit each anchor in turn. Expect `/acquisition_anchor` and `/observations/1/timing/receipt_anchor`. Exercise an inconsistent local anchor through the existing construction checks. Change the observation producer instance and its receipt clock producer together in a positive foreign-domain case. For a referenced foreign primary, rebuild its pin and omit `freshness_age_ns` for success. Setting it to zero must fail at `/samples/0/freshness_age_ns`.
- [x] **Test integer endpoints.** In `test_utc_interval_boundaries` place acquisition at `2400-02-29T23:59:59.999999998Z` with uncertainty 1 ns. For receipt on March 1 at 1 ns with uncertainty 2 ns the bounds touch. At 2 ns they miss by 1 ns. Accept overlap and earlier disjoint intervals too. Update receipt UTC and anchor UTC together, and acquisition UTC and anchor UTC together. Use observation-only frames when varying acquisition to isolate the interval rule. Check both anchor roles at `0001-01-01T00:00:00.000000000Z` and `9999-12-31T23:59:59.999999999Z` with zero uncertainty and then 1 ns. Reject either invalid endpoint at the relevant anchor's `/uncertainty_ns`, even when the endpoint would be unused in the comparison. For a late interval report `/observations/1/timing/receipt_utc`. Use `/acquisition_anchor/uncertainty_ns` and `/observations/1/timing/receipt_anchor/uncertainty_ns` for the endpoint cases. Confirm the raw record is at index 1 when checking indexed diagnostics. Assert the Task 1 error context throughout.
- [x] **Confirm red.** Run `uv run --locked --all-groups python -m unittest tests.test_frame_timing -v`. Verify that invalid unused or foreign receipts pass incorrectly before adding the checks.
- [x] **Implement the timing rules.** In `_validate_frame_observations`, call `_validate_receipt(frame, raw, index)` after the current observation passes its identity and scope checks. Preserve per-sample exact age checks in `_validate_one`. For a shared domain compare full declarations and use `compare_clock_readings` for order. For different IDs require both anchors, relying on the immutable models' exact local matches. Use the timing layer's `_utc_parts` parser from `src/xplane_fdau/contracts/_timing_validation.py` on `anchor.utc.value`, `datetime.date.toordinal()` and Python integers. For UTC parts `y, m, d, h, minute, s, ns`, calculate the center as follows.

  ```python
  days = date(y, m, d).toordinal() - 1
  center = (((days * 24 + h) * 60 + minute) * 60 + s) * 1_000_000_000 + ns
  ```

  Check both closed endpoints against `0 <= endpoint < date.max.toordinal() * 86_400_000_000_000`. Reject when receipt lower exceeds acquisition upper. Avoid floating point, datetime truncation, drift inference and extrapolation. Preserve frame context on timing errors and add the private module to the installed inventory.
- [x] **Confirm green.** Run `uv run --locked --all-groups python -m unittest tests.test_frame_timing tests.test_frame_validation tests.test_measurement_frame tests.test_sample_lineage tests.test_installed_smoke -v`. Require all cases to pass, including same-domain freshness and the one-nanosecond gap. Run focused static checks. Stage the Task 2 paths and commit `feat: check frame receipt timing across clock domains`.

## Task 3 — Prove installed validation and document its boundary

**Files:** Modify `tools/installed_smoke.py`, `tests/test_installed_smoke.py` and `CHANGELOG.md`.

**Interfaces:** Extend `smoke_sample_validation() -> None` using its already compatible catalogs, primary, derived sample, observation and stale pin. Keep the separate C3.4 frame interchange fixture for its existing purpose.

- [x] **Test smoke sensitivity.** Add `test_installed_frame_validation` to require a successful call on a loaded canonical frame followed by a stale observation pin. Patch `acquisition.validate_frame` to always return `None` and require `SmokeError` for the missed rejection. A wrong pointer or identity must also fail the smoke. Run `uv run --locked --all-groups python -m unittest tests.test_installed_smoke -v` and confirm the missing validation call leaves the sentinel undetected.
- [x] **Exercise the installed API.** Reuse the family, version and frame ID in `smoke_measurement_frame`. Construct the frame with the primary's scope and evaluation instant, canonical `(primary, derived)` and the original observations. Round-trip through v1 bytes and require validation to return `None`. Substitute only the stale primary in a single-sample frame and round-trip again. Require the precise indexed observation hash pointer and sample context from Task 1. Wrap unexpected success or context loss in `SmokeError`. Add the pure validator and scope of its checks under unreleased `0.1.0` in the changelog.
- [x] **Confirm green.** Run `uv run --locked --all-groups python -m unittest tests.test_installed_smoke tests.test_public_api tests.test_frame_validation tests.test_frame_timing -v`. Require all tests and focused static checks to pass. Stage only the Task 3 paths and commit `test: prove frame closure through installed acquisition imports`.

## Execution and acceptance evidence

- [x] After plan approval and method selection, use `superpowers:using-git-worktrees` to isolate execution from clean reviewed inputs. Carry the reviewed selection edit and plan into the execution checkout. Apply changes only to the authorized child and record approval in the plan header. Use the backlog adapter to register the approved plan, select C3.5 and transition to implementation. Preview each mutation, review its diff and audit, then apply with the original target digest. Confirm `execute_plan` for C3.5 before starting Task 1.
- [x] For each task run focused `unittest` red and green, then `uv run --locked --all-groups ruff check` and `uv run --locked --all-groups ruff format --check` on the task's Python paths and `uv run --locked --all-groups ty check`. Keep commit hooks enabled. Record the failing assertion, passing result and technical revision in the existing C3.5 evidence workflow.
- [x] Obtain independent review of the complete change against the approved design and all four gates. Reproduce findings with focused tests, correct them and resolve review before the final gate.
- [x] The two new shipped modules affect wheel inventory. Run `uv run --offline --frozen --all-groups python .codex/skills/hygiene/scripts/hygiene.py --keep-artifacts` once on the stable candidate. Require successful quality, backlog, docs and package checks. Record the exact revision and retained wheel and sdist hashes.
- [x] Create a fresh external environment with `uv venv --offline --python 3.12.16 <external-venv>`. Run `uv pip install --offline --no-deps --python <external-python> <retained-wheel>`, then from outside the checkout run `<external-python> <absolute-path-to-tools/installed_smoke.py> 0.1.0`. Require installed origins, dependency-free metadata, both frame cases and existing FDR checks.
- [x] Record four evidence receipts under `.superpowers/sdd/2026-12-26-c3-5-frame-closure-validation/`, reconcile the selected release scope and complete the approved lifecycle through the adapter. Run `uv run python .codex/skills/backlog-status/scripts/backlog_status.py audit` and `uv run python .codex/skills/backlog-status/scripts/backlog_status.py next`. Require zero findings and verified C3.5 at 4/4. Record the clean reviewed HEAD before offering integration. Reuse the gate on an exact verified fast-forward per project policy.

## Plan audit

Line references below use the approved [design](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) and [backlog](https://github.com/tvproductions/xplane-fdau/blob/914845ac4aeb2b7efa7e4b2458d2715fc9823c72/BACKLOG.md). The task and test names identify the planned evidence.

| Intent | Scoped requirement | Assessment |
| --- | --- | --- |
| Design 1244–1257, 1260–1277 | BACKLOG 355–356, unique members and complete references | Aligned |
| Design 1244–1249 | BACKLOG 357, reject noncanonical order | Aligned |
| Design 1232–1242, 1265–1295, 1422–1462 | BACKLOG 358, scope and timing context | Aligned |
| Design 1247–1249 | BACKLOG 359, corroborating bindings | Aligned |

| Scope | Plan and verification | Assessment |
| --- | --- | --- |
| Gate 1 | Task 1, `test_frame_unique_members`, `test_frame_exact_pins` and `test_frame_derived_parent` with distinct UUIDs and sequences, plus Task 3 installed rejection | Aligned |
| Gate 2 | Task 1, reversed pair, C3.4 constructor and re-signed loader regressions | Aligned |
| Gate 3 | Tasks 1–2, `test_first_failure_follows_sample_order`, `test_stale_pin_precedes_late_arrival`, `test_fractional_tick_reference_context`, scope, anchor and endpoint tests | Aligned |
| Gate 4 | Task 1, distinct binding pins for one measurement at equal sequence | Aligned |

### Review corrections

| Finding | Correction and regression evidence |
| --- | --- |
| A later member could mask a stale pin in the first sample | Task 1 interleaves member checks with [per-sample validation](https://github.com/tvproductions/xplane-fdau/blob/914845ac4aeb2b7efa7e4b2458d2715fc9823c72/src/xplane_fdau/acquisition/validation.py#L78). Tasks 1 and 2 pair a stale pin with later scope, identity and timing faults and check the reported error again after repair. |
| The derivation fixture could reuse the parent's UUID or sequence | Task 1 gives the child `uid(70)` and sequence 0 and the parent `uid(71)` and sequence 1. The [derivation helper](https://github.com/tvproductions/xplane-fdau/blob/914845ac4aeb2b7efa7e4b2458d2715fc9823c72/tests/test_sample_closure_validation.py#L24) pins the final parent. |
| Direct ordering alone misses fractional age on pinned evidence | Task 2 compares the same observation with and without a reference. [Age validation](https://github.com/tvproductions/xplane-fdau/blob/914845ac4aeb2b7efa7e4b2458d2715fc9823c72/src/xplane_fdau/acquisition/_sample_evidence.py#L19) uses the [reference pointer](https://github.com/tvproductions/xplane-fdau/blob/914845ac4aeb2b7efa7e4b2458d2715fc9823c72/src/xplane_fdau/acquisition/_sample_lineage.py#L15). |

**Planning verdict:** PASS after revision. The three review findings have specific implementation steps and regression cases. The revised plan was approved on December 26. The completion record links the delivery evidence.
