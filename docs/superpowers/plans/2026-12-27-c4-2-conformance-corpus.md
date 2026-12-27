# C4.2 Version 1 conformance corpus implementation plan

- **Governance:** active
- **Status:** in_progress
- **Date:** 2026-12-27
- **Roadmap child:** `C4.2`
- **Source specification:** `docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md`
- **Approval:** 2026-12-27 — Jeff approved the revised plan in chat. Direct execution with independent review.
- **Completion evidence:** —

> **For agentic workers:** After approval, use `superpowers:executing-plans` or `superpowers:subagent-driven-development` as selected. Track steps with checkboxes.

**Goal:** Give implementers the same five-family inputs and independently checked answers, with a machine-readable Python result for every case.

**Architecture:** The wheel carries the authoritative v1 files. The Python runner dispatches the original bytes to each family's public loader and serializer. Separate source tests verify the answers, semantic relationships and two mirrors, then distribution checks verify what reaches an installed consumer.

**Stack:** Python 3.12.16, uv 0.14.0, unittest, hashlib, importlib.resources, pathlib, subprocess and existing standard-library contract code.

**Spec:** [Manifest and protocol](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#schema-and-conformance-corpus), [verification matrix](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#canonical-json-tests) and [C4.2 acceptance](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#c42-accepted-rejected-and-canonical-conformance-corpus).

## Scope and release

The planning base is the clean C4.1 handoff on `main` at `42d6e77`. C4.1 passed 4/4. The guarded selection cleared it and returned `write_plan` for C4.2. C4.2 stays specified at 0/4 through draft review. User approval of this plan is the entry condition for implementation.

On December 27, `git ls-remote --tags origin` returned no tags and `gh release list --limit 1 --json tagName` returned an empty list. The selected first release in `BACKLOG.md` stays at **0.1.0**. M0, B1.1 and C1.1 through C4.1 are verified. C4.2 supplies the fixtures already in that scope. Keep the v1 contracts, Python 3.12 range, zero runtime dependencies, project version, runtime mirror, lock metadata and changelog aligned. Check these at closeout.

C4.3 owns public API and documentation closure. C4.4 owns the full artifact matrix and release review. Acquisition orchestration, recording/replay and projection with G1 belong to later bundles. Preserve the native FDR CLI, the version-only root and existing contract semantics. Use synthetic evidence only. Release acceptance includes independent review, source and installed proof and applicable STRICT evidence. Publication requires its own decision.

## Review focus

1. A manifest can lose a family or disposition and still report all remaining cases passed. Task 3 checks the full published matrix independently.
2. A host JSON encoder can change a number before hashing. Task 3 fixes the exact numeric tokens and two independent digests. Task 2 checks the input and output bytes against the pinned answer.
3. A stale pin can mask late receipt. Task 3 varies one unreferenced observation around acquisition and checks which validator fails first.
4. A loader can accept a record whose catalog pin fails later. Task 3 publishes the validator inputs, operation and exact outcome for every context check.
5. A checkout copy can mask a missing wheel file. Task 4 runs outside the checkout and proves the resource origin and all three archive trees.

## Start after approval

- [x] Record the dated approval and execution method in this file, set status to `approved` and inspect `git status -sb`. Run all commands in the C4.2 worktree unless explicitly external.
- [x] For each lifecycle command below, prefix it with `uv run python .codex/skills/backlog-status/scripts/backlog_status.py`. Preview it, inspect the exact diff and require zero findings. Repeat with that preview's original `--target-sha256 <digest> --apply`. Check the result before the next command.
- [x] Apply `transition C4.2 planned --expect specified --plan docs/superpowers/plans/2026-12-27-c4-2-conformance-corpus.md`, then `select C4.2 --expect-current none`. Set the plan status to `in_progress`, then apply `transition C4.2 in_progress --expect planned`. Require a clean audit and `execute_plan` for C4.2.
- [x] Use `uv run --locked --all-groups python -m unittest` followed by the listed modules and `-v` at every red and green step. Keep hooks enabled. Each proposed local commit below includes its reviewed task paths and checklist update under the project's commit authority.

## Task 1 — Validate the manifest before reading cases

**Create** `src/xplane_fdau/conformance/__init__.py`, `src/xplane_fdau/conformance/_manifest.py` and `tests/test_conformance_manifest.py`. The package initializer contains only a docstring. Define `read_manifest(path: Path) -> tuple[Case, ...]` with immutable common fields and separate success and rejection variants. Raise `CorpusError` for invalid metadata and unreadable resources. Use a temporary corpus in this test module.

- [x] Write `test_exact_manifest`, `test_case_variants`, `test_family_matrix` and `test_resource_paths`. Start from a valid canonical manifest. Omit each required field, mix variants, add unknown properties, duplicate a JSON key, use bool or real versions, empty cases, unsorted or repeated IDs, wrong identifiers, unknown families, invalid digest spelling and invalid pointers. Include root `""`, `/a~1b~0c`, empty pointer segments and illegal tilde escapes.
- [x] Run `tests.test_conformance_manifest`. Confirm the missing reader fails first. After introducing the reader, reproduce each missing check with a single mutation.
- [x] Parse UTF-8 strictly with duplicate detection. Compare the complete input to the project's canonical document encoding, including one LF. Use `xplane_fdau.contracts.canonical_json._encode_document` for protocol objects with arrays and paths. Keep that import inside conformance. Require exactly `corpus_schema_version` equal to integer 1 and nonempty `cases`. Check exact keys, integer 1 for `schema_version`, strictly increasing unique `test.*` case IDs, Identifier requirement IDs and the five literal family URIs in design lines 180–186. Reuse the C1.2 Identifier grammar and 255-character limit. Require NFC and prohibit nulls.
- [x] Require `case_id, requirement_id, contract_family, schema_version, disposition, input_resource` plus only `canonical_resource, canonical_sha256` for accepted/canonical or `expected_error_class, expected_path` for rejected. Pin the six names in design lines 1559–1562. Check lowercase 64-digit hex and RFC 6901 syntax. Reject inconsistent digests for shared canonical paths. In the **published inventory test**, require all 15 family/disposition cells. Allow a valid small external manifest to exercise the runner.
- [x] Resolve resource strings below the manifest's parent. Inspect original POSIX segments before path normalization. Enforce the matching disposition directory, unique inputs and canonical targets under `canonical/`. Reject absolute, drive, UNC, colon, backslash, empty, dot and parent segments, escapes via links and aliases of an existing input. Use regular files and read bytes once for execution. Test missing, unreadable and escaping resources before invoking any loader, including a later missing file. Reject malformed `~2` and trailing `~` even in nested paths. Keep malformed **case input** available to the designated loader.
- [x] Repeat `tests.test_conformance_manifest` and require green. Proposed commit `feat: validate v1 conformance manifests and resource paths`.

## Task 2 — Run one manifest and report all outcomes

**Create** `src/xplane_fdau/conformance/_runner.py`, `src/xplane_fdau/conformance/__main__.py` and `tests/test_conformance_runner.py`. Consume Task 1's cases through `run_manifest(path: Path) -> tuple[int, bytes]`. The module entry point accepts one manifest path, writes binary stdout and exits with the returned status. Guard execution on import.

- [ ] Write `test_five_codecs`, `test_failure_variants`, `test_status_and_stdout` and `test_ordered_results`. Use temporary inputs from the existing catalog golden bytes and raw/sample/frame wire helpers. Pin exact output bytes independently for a pass and a mixed run. Run `tests.test_conformance_runner` and confirm the absent runner fails.
- [ ] Map each family URI suffix to its own `loads_<stem>_v1` and `dumps_<stem>_v1` pair. Use `measurements` for `measurement_catalog`, `bindings` for `source_binding_catalog` and `acquisition` for `raw_observation`, `measurement_sample` and `measurement_frame`. Dispatch by the manifest even for wrong-version input. Pass the original bytes and resource name as source. Catch only the six leaf contract errors as case observations.
- [ ] Compare exact exception class name and `.path`. On load success compare emitted bytes to the named bytes and their SHA-256 to the pinned digest. Also require canonical input equality for the canonical disposition. Check original input against its SHA-256 for canonical cases. A changed byte, wrong digest, wrong class, wrong pointer or unexpected success must independently fail. Keep running subsequent cases.
- [ ] Produce canonical UTF-8 plus LF with exactly `protocol_version=1`, `implementation_id="xplane_fdau.python"`, `implementation_version=xplane_fdau.__version__` and ordered `results`. Emit only `case_id` and `result="passed"` on success. A failed result adds either `actual_error_class` and `actual_path` for observed rejection or `actual_sha256` of emitted bytes for observed success. Omit optional diagnostics. Validate the result shape independently in tests with missing, duplicate, reordered, extra and unknown fields or cases and mixed failure variants.
- [ ] Exercise `python -m xplane_fdau.conformance <manifest>` by subprocess. Require 0 for all pass, 1 with a complete result for mismatches, 2 with empty stdout for bad arguments, malformed manifest or unreadable resource. Include a canonical case with equivalent whitespace added, a rejected case that loads and a successful case whose expected bytes change while the digest stays fixed. Verify exact LF on Windows.
- [ ] Repeat `tests.test_conformance_runner tests.test_conformance_manifest tests.test_runtime_import_boundary` to green. Proposed commit `feat: report ordered v1 conformance results`.

## Task 3 — Pin independent answers and exercise the six boundaries

**Create** `src/xplane_fdau/conformance/v1/manifest.json` and its `accepted/*.json`, `canonical/*.json`, `rejected/*.json`, plus `tests/test_conformance_corpus.py` and `tests/test_conformance_boundaries.py`. Use the corpus module for independent answers and the boundary module for the six domains. The companion files are listed below. Add `-text` rules to `.gitattributes` for `src/xplane_fdau/conformance/v1/**`, `tests/fixtures/contracts/v1/**` and `docs/contracts/conformance/v1/**` to preserve arbitrary input bytes. Task 4 copies these same relative files.

- [ ] Write `test_published_matrix` with a literal five-by-three table, required boundary IDs and all six exact rejection classes. Write `test_golden_bytes` to check every accepted and canonical digest, original canonical bytes, reloaded bytes and final LF. Write `test_rejection_pointers` to check each named failure through the public loader. Run `tests.test_conformance_corpus` and confirm the missing manifest.
- [ ] For each stem below use `canonical/<stem>.json`, `accepted/<stem>.json` and `rejected/<stem>.json`. Name cases `test.<stem>.<disposition>` and requirements `contract.<stem>.v1`, mapping underscores to hyphens only in family URI suffixes. Use reordered or indented accepted input with the same canonical answer. A canonical case points to itself. Place every linked success file under `canonical/` with its own ID. Use the following base table as the independent oracle.

| Stem | Input authority | Rejected mutation | Exact class and pointer |
| --- | --- | --- | --- |
| measurement_catalog | `tests/measurement_catalog_support.py` GOLDEN_CATALOG | add key `bad~/field` | ContractShapeError `/bad~0~1field` |
| source_binding_catalog | `tests/binding_catalog_support.py` GOLDEN_CATALOG | schema version 2 and malformed body | UnsupportedContractVersionError `/schema_version` |
| raw_observation | `tests/raw_observation_support.py` raw_observation_wire | sequence 9223372036854775808 | CanonicalJSONError `/sequence` |
| measurement_sample | `tests/test_measurement_sample_io.py` → `signed(sample_wire())` | replace the valid outer hash with 64 zeroes | ContractHashError `/content_hash` |
| measurement_frame | `tests/measurement_frame_support.py` frame_wire | reverse the two samples and sign again | ContractValidationError `/samples/1` |

- [ ] Fix UUIDs, synthetic IDs and wire bytes in Git. For each catalog definition follow the independent preimage examples in `tests/test_measurement_catalog_io.py` and `tests/test_source_binding_catalog_io.py`. Include the catalog family and version around the definition as specified in design lines 398–416. For a record omit only its own root `content_hash`, retain all nested hashes and include the final LF. Compute the SHA-256 of the preimage, insert it as `content_hash`, then compute `canonical_sha256` over the entire canonical file with its final LF. Pin both expected values outside the production codecs. Check the three trees after fresh checkout with `git ls-files --eol` and direct byte comparisons in Task 4.

- [ ] In `test_sample_hash_control` show that the placeholder from `sample_wire()` fails at `/content_hash`. Replace it with the digest from `tests/test_measurement_sample_io.py` using `signed(sample_wire())` on this fixed ASCII input. Check both digests against the table in “Independent byte vectors” before loading. Add `test_pinned_preimages` for the sample row here and extend it with the array rows after the boundary tests fail. Reorder the signed bytes for the accepted case. Change only the outer hash to 64 zeroes for the rejected case. Require the valid control to pass and the mutation to raise ContractHashError at `/content_hash`.
- [ ] Run `tests.test_conformance_corpus tests.test_conformance_runner` and require the base 15 cases green. Run `uv run --locked python -m xplane_fdau.conformance src/xplane_fdau/conformance/v1/manifest.json`. Require one passing result per ID.
- [ ] In `tests.test_conformance_boundaries` add `test_numeric_tokens`, `test_numeric_preimages`, `test_unicode_bytes`, `test_timing_and_order`, `test_lineage` and `test_catalog_pins`. Require each named fixture and check its declared requirement, disposition, observed bytes or exact leaf error and path. Run `tests.test_conformance_boundaries` and confirm the new boundary cases are absent.
- [ ] Add the following resources below the indicated disposition, using `<slug>.json` and `test.boundary.<slug>` IDs. For new canonical counterparts use `test.golden.<slug>` IDs. Give every extra successful input its own canonical file and canonical case unless an existing output is identical. Set requirement IDs to `contract.numeric`, `contract.unicode`, `contract.timing`, `contract.ordering`, `contract.lineage` or `contract.references`. Pin an explicit coverage table in the tests so dropping one boundary fails even with a complete family matrix.

| Domain | Resources and proof |
| --- | --- |
| Numeric | Use the two accepted arrays and literal answers below. Reject `integer_high`, `integer_low`, `real_overflow`, `real_underflow`, `bool_integer`, `nonfinite` and `duplicate` using scalar evidence or raw text mutations. Require CanonicalJSONError for range failures, ContractShapeError for the Boolean at `/value_evidence/value/value` and ContractParseError for NaN at root and duplicate sequence at `/sequence`. Set the integer input value to true and keep the integer representation. For real failures use 1e999 and 1e-999 at the scalar pointer. |
| Unicode | Accepted `text` puts escaped NFC é, a supplementary character, quotation mark, backslash, slash and controls in string evidence. Pin UTF-8 and escaping. Use separate rejected `bad_utf8` with a single 0xff byte at root and ContractParseError. Add a direct object-key control for U+E000 before U+10000 using `contracts.canonical_json._encode_document`. Reject `decomposed`, `surrogate` and `duplicate_nested` using a non-NFC string, escaped lone surrogate and literal repeated observation sequence at `/observations/1/sequence`. Require CanonicalJSONError at `/value_evidence/value/value` for both string domain failures. Retain original input bytes. Test non-string dictionary keys directly in `tests/test_conformance_boundaries.py`. |
| Timing | Accepted `clock` preserves nanosecond UTC, an exact clock anchor with uncertainty and omitted source timing. Reject `anchor_drift` by changing acquisition UTC correlation and re-signing as in `tests/test_measurement_frame_io.py`, expecting ContractValidationError at `/acquisition_anchor/utc`. Reject `clock_owner` at `/timing/receipt_clock/producer_instance_id` using the wrong producer with a fresh hash and ContractValidationError. |
| Ordering | Accepted `arrival` reverses frame observations, preserves sample order and changes the frame digest. Check both ID sequences. For `duplicate_nested` include a separate overflow and expect ContractParseError to win. Check the signed descending-sample base case and `catalog_order` using `tests/test_measurement_catalog_io.py` raw_pair with signed reversed definitions at `/definitions/1/definition_id` (ContractValidationError). |
| Lineage | Accepted `inline` embeds complete raw evidence. Accepted `derived` preserves ordered inputs and an exact algorithm pin. Reject `inline_status` with unavailable status and a present value at `/observation_lineage/0/observation/value_evidence/kind` after refreshing both hashes. Reject `frame_inline` at `/samples/0/observation_lineage/0/kind`. Both raise ContractValidationError. |
| References | Reject `missing_observation` at `/samples/0/observation_lineage/0/observation_ref/record_id` with a valid outer hash. Reject `nested_hash` at `/samples/0/content_hash` after altering sample sequence and updating only the frame hash. Expect ContractValidationError and ContractHashError respectively. Add a valid pair of linked catalogs and a frame using `tests/frame_validation_support.py` frame_case as the model. |

### Independent byte vectors

- [ ] In `tests/test_conformance_corpus.py` extend `test_pinned_preimages` with the two array rows below. In `tests/test_conformance_boundaries.py` add `test_numeric_preimages`. Run `tests.test_conformance_corpus tests.test_conformance_boundaries` and reproduce the real-array failure with `tests/test_raw_observation_io.py` → `signed` on the decoded accepted input. Its default number spellings produce ContractHashError at `/content_hash`. Use the first two rows for both the accepted case and its canonical counterpart. The sample row applies to the base pair.

| Fixture | SHA-256 of root preimage (`content_hash`) | SHA-256 of canonical file (`canonical_sha256`) |
| --- | --- | --- |
| `real_vector` | `987c5dea09754842497dedae25dc91bae90d0b600e6be51babfa0cfda673a724` | `cf0e443ff907ac6ec6a8914c784f017486accaebd5801b305d63987cc5b2620c` |
| `integer_limits` | `ee62b3250fd580a130059c7eca5b4080cc8dce9e5fb15db169c244d3a299f0de` | `163c7cbd1a5460273cbb6e8e911e2fd8276ddb8ab084437543c5ff3ad7306126` |
| `measurement_sample` | `c3acc8325e585867795357a593551e35616fd306be4a63603315b9edb2730786` | `d2b4f0cdcae6637b6b824babf275d9e62a330d389f3ccc99ab91d9478dfe3737` |

- [ ] Start each array from `tests/raw_observation_support.py` → `raw_observation_wire()`. Set `observed_representation` and the inline `representation` to `variable_array`. Use `observed_shape` of `[10]` or `[3]` and set both `observed_element_representation` and `element_representation` to `real` or `integer` respectively. Set `/value_evidence/value/value` to the temporary string `test.tokens`. Use `independent_bytes` only for the ASCII envelope. Assert exactly one quoted marker, then replace that whole token with the indicated literal ASCII array before hashing. Preserve the existing IDs and all other fields.

| Fixture | Accepted input tokens | Canonical tokens |
| --- | --- | --- |
| `real_vector` | `[-0.0,1e0,5e-324,1.7976931348623157e308,1.0,1.0000000000000002,1e-7,1e-6,1e20,1e21]` | `[0.0,1.0,5e-324,1.7976931348623157e+308,1.0,1.0000000000000002,1e-7,0.000001,100000000000000000000.0,1e+21]` |
| `integer_limits` | `[-9223372036854775808,9223372036854775807,-0]` | `[-9223372036854775808,9223372036854775807,0]` |

- [ ] Cross-check the real spellings against `tests/test_contract_binary64.py` and design lines 383–395. Build both the preimage and the canonical answer with the right column. Substitute the left column only in the accepted document, retaining the same embedded digest. Freeze the answers in Git. Verify both forms load and re-emit the literal right-hand document byte for byte. Assert exactly one final LF. Include controls that change a single numeric token or remove the LF and require a failed comparison. The runner reads the checked-in answers. The golden tests calculate expectations independently of its loaders and serializers.

### Context expectations for other implementations

**Create** `docs/contracts/conformance/v1-context.json` and `tests/test_conformance_context.py`. Publish the table next to `v1/` in the docs. Other implementations can resolve every input from the published manifest and replay each check without Python fixture builders. Keep the three corpus trees byte-identical and retain the exact manifest, result and CLI contracts in design lines 1544–1617.

- [ ] Write `test_context_inventory`, `test_context_outcomes` and `test_receipt_threshold` first. Run `tests.test_conformance_context` and require failure for the missing table. Pin the following 16 IDs and outcomes independently. Write `check_context(manifest: Path, companion: Path) -> tuple[str, ...]` in the context test module. Return matched IDs in table order and raise AssertionError on any difference. Read both files as bytes from the supplied paths. In this test module add a guarded two-path script entry that calls `check_context` and prints the matched IDs. Use only the standard library and the installed public contract APIs for this operation. Test a dropped row, unknown or duplicate ID, unresolved catalog, swapped input families, wrong operation, wrong class and a one-segment pointer change.
- [ ] Publish UTF-8 canonical JSON with one LF, `context_version` equal to integer 1 and `checks` sorted by unique `case_id`. Each check has exactly `case_id`, `operation`, `measurement_catalog_id`, `binding_catalog_id` and `expected`. Use `test.context.<slug>` for the subject. Use `test.context.measurements` for the canonical reference measurement catalog. Use `test.context.bindings` for the canonical reference binding catalog and the passing `bindings` subject. For `bindings`, require `binding_catalog_id` to equal `case_id`. For other operations use the reference pair. Set `expected` to `{"result":"passed"}` or `{"error_class":"ContractValidationError","path":"<pointer>","result":"failed"}`. The table below specifies every pointer. Include each listed subject in the manifest as a canonical input at `canonical/<slug>.json` with its own ID and digest. Set `requirement_id` to `contract.timing` for receipt and clock cases, `contract.ordering` for duplicate sequence, `contract.lineage` for parent cases and `contract.references` for the remaining cases.
- [ ] Resolve each ID through the manifest, verify its canonical bytes and digest and load each record first. Dispatch `bindings` to `validate_binding_catalog(bindings, measurements)`, `frame` to `validate_frame(frame, measurements, bindings)` and `closure` to `validate_sample_closure(frame.samples, frame.observations, measurements, bindings)`. The `frame` and `closure` operations both take a frame resource. Preserve array order. Require a successful wire load even when the contextual check is expected to fail. Compare the validator's exact class and pointer. Count a row as matched only when its operation produces the specified outcome. Require the complete table to run alongside the one-input suite.

| Case suffix | Operation | Construction from the valid control | Expected outcome |
| --- | --- | --- | --- |
| `bindings` | bindings | Linked pair from `frame_case()` | Pass |
| `missing_definition` | bindings | Use `test.missing` for the measurement ID on the binding | `/definitions/0/measurement_ref` |
| `stale_definition` | bindings | Use 64 zeroes for its definition hash | `/definitions/0/measurement_ref/definition_hash` |
| `base` | frame | Original linked frame | Pass |
| `receipt_before` | frame | Second receipt at 9 | Pass |
| `receipt_equal` | frame | Second receipt at 10 | Pass |
| `receipt_after` | frame | Second receipt at 11 | `/observations/1/timing/receipt_reading` |
| `stale_and_late` | frame | Change the primary receipt to 11 and retain its previous pin in the late frame | `/samples/0/observation_lineage/0/observation_ref/content_hash` |
| `clock_conflict` | frame | Add an observation and change its clock resolution from 1 to 2 | `/observations/1/timing/receipt_clock` |
| `anchored` | frame | Compare two clock domains using valid UTC anchors | Pass |
| `unanchored` | frame | Omit the second receipt anchor in `anchored` | `/observations/1/timing/receipt_anchor` |
| `stale_observation` | frame | Change only the sample’s observation pin to 64 zeroes | `/samples/0/observation_lineage/0/observation_ref/content_hash` |
| `duplicate_sequence` | frame | Append a second sample with ID `uid(71)` and the same sequence | `/samples/1/sequence` |
| `derived_ok` | closure | Supply child and pinned parent in that order | Pass |
| `missing_parent` | closure | Supply only the child | `/samples/0/derivation/inputs/0/sample_ref` |
| `stale_parent` | closure | Change the supplied parent sequence from 1 to 2 while keeping the child pin | `/samples/0/derivation/inputs/0/sample_ref/content_hash` |

- [ ] Use `tests/frame_validation_support.py` → `frame_case()` to establish the linked frame and catalogs. Use `tests/test_binding_catalog_validation.py` for the catalog mutations and `tests/test_frame_validation.py` for frame pins. Refresh affected definitions, records and their containers from the inside out. Preserve exactly the deliberately stale reference in each stale case. Assert the exact lineage pointer for `stale_and_late` and `stale_observation`. Keep unrelated fields fixed. For the duplicate sequence use a fresh ID with the original sample sequence.
- [ ] Follow `tests/test_frame_timing.py` → `test_receipt_order` for the three receipt cases. Set acquisition, primary receipt and sample evaluation to tick 10 in the same monotonic domain. Recompute the primary hash, refresh its sample reference, then recompute sample and frame hashes. Append a second unreferenced observation at index 1 using `uid(55)`. Change only its receipt tick across the three inputs, refreshing its hash and the outer frame hash each time. Assert identical primary bytes, sample bytes and lineage pins in all three. Require two successes and one exact failure at the second receipt. For `stale_and_late`, retain that late second observation, move the primary to 11 and refresh its own hash and the frame hash while preserving the old sample pin. Require the stale reference to win. For `clock_conflict`, use a second unreferenced copy at the original tick with `uid(55)` and the same domain ID.
- [ ] For `anchored`, follow `FrameTimingTests.correlated` in the same file. Use the base receipt UTC for both timestamps, zero uncertainty, an empty sample array and a second observation `uid(55)` in domain `uid(80)` at tick 123. For `unanchored`, omit only that observation's receipt anchor and refresh both enclosing hashes. Require a successful load followed by ContractValidationError at `/observations/1/timing/receipt_anchor`. This isolates a foreign clock from a conflicting definition of the same clock.

- [ ] Build the derived controls from the original base with `tests/test_sample_closure_validation.py` → `derived`. Use child ID `uid(70)` at sequence 0 and parent ID `uid(71)` at sequence 1. Pin the valid parent before omission or mutation. Run `tests.test_conformance_context tests.test_frame_timing tests.test_frame_validation tests.test_sample_closure_validation` and require all 16 outcomes to match. In a disposable copy remove the late case and then alter its expected path. Each mutation must independently fail the contextual check.
- [ ] Run `tests.test_conformance_corpus tests.test_conformance_boundaries tests.test_conformance_context tests.test_canonical_json tests.test_contract_binary64 tests.test_frame_timing tests.test_frame_validation tests.test_sample_lineage tests.test_binding_catalog_validation`. Require green. Run `uv run --locked python tests/test_conformance_context.py src/xplane_fdau/conformance/v1/manifest.json docs/contracts/conformance/v1-context.json` and capture the full list of matched IDs. Run the runner again and compare ordered IDs and the full passing count with the manifest. Review expected answers against the approved design before changing a failing vector. Escalate any discovered contract conflict at its owning child.
- [ ] Proposed commit `test: pin independent v1 contract vectors and publish contextual checks`.

## Task 4 — Verify mirror bytes, archives and installed execution

**Create** `tests/test_conformance_resources.py` and both full v1 mirrors in `tests/fixtures/contracts/v1/` and `docs/contracts/conformance/v1/`. **Modify** `pyproject.toml`, `tools/release.py`, `tests/test_release_tool.py`, `tools/installed_smoke.py` and `tests/test_installed_smoke.py`. Use the existing release and smoke entry points.

- [ ] Write `test_three_exact_trees` to compare relative names and raw bytes to the union of manifest, inputs and canonical answers. Mutate a temporary mirror by removing, adding and swapping files and changing LF to CRLF. Verify the sibling `v1-context.json` is discoverable under the published docs path and excluded from each v1 tree. Include an extra file in all three trees and a symlink. In release tests require wheel package files and three sdist copies, corrupting or deleting each independently. Recompute wheel RECORD during payload mutations.
- [ ] Add `test_installed_conformance` with a missing case, unexpected module, initializer sentinel and changed expected hash. Exercise CLI failure and successful execution in fresh processes. Run `tests.test_conformance_resources tests.test_release_tool tests.test_installed_smoke` and identify the missing mirrors, release inventory and installed checks.
- [ ] Copy the authoritative files once by relative path as bytes. Add `source-include = ["tests/fixtures/contracts/v1/**", "docs/contracts/conformance/v1/**"]` in `[tool.uv.build-backend]`. Keep source package discovery. In `tools/release.py` derive the exact v1 file set from the checked manifest, compare the package to it and require identical mirror bytes in the source and sdist. Extend `_check_sdist` and the synthetic archive builder in `tests/test_release_tool.py` for those exact files and parent directories. Keep wheel checks, link, traversal, duplicate, metadata and extra-member checks strict. Require the package and both mirrors to match byte for byte in the sdist. Test the wheel omits both mirrors and the sdist excludes unrelated tests and docs.
- [ ] Extend `tools/installed_smoke.py` with the exact new modules and a reviewed literal list of v1 resource paths independent of installed discovery. Preserve the pre-import inventory barrier, including `conformance/__init__.py` and safe caches. After that check use `importlib.resources.files("xplane_fdau.conformance").joinpath("v1", "manifest.json")` from the installation. Pin the reviewed manifest digest as a constant in the smoke tool, run all cases on those bytes and fail smoke for any missing, reordered or failed result. Check the data path and loaded package reside outside the checkout in external execution. Keep the standalone tool usable without checkout helpers.
- [ ] Run `tests.test_conformance_context tests.test_conformance_resources tests.test_release_tool tests.test_installed_smoke tests.test_schema_inventory tests.test_runtime_import_boundary tests.test_public_api`. Require green. Run `uv run --locked --all-groups ruff check src/xplane_fdau/conformance tools/installed_smoke.py tools/release.py tests` and `uv run --locked --all-groups ruff format --check src/xplane_fdau/conformance tools/installed_smoke.py tools/release.py tests`. Run `uv run --locked --all-groups ty check`. Proposed commit `build: verify conformance bytes in source and installed artifacts`.

## Reviewed candidate and acceptance

Use `.superpowers/sdd/2026-12-27-c4-2-conformance-corpus/` for the evidence paths below. Follow the C4.1 evidence headers, using C4.2 and the actual decision dates.

- [ ] After focused green, write and explicitly stage `completion.md` as passed verification. Mark this plan completed and link its completion evidence. Apply `transition C4.2 implemented --expect in_progress`.
- [ ] Obtain independent review of the entire change and all four gates. Review fixture derivation, the six errors, pointer escaping, status variants, mirror drift and the installed boundary. Fix findings test-first. Stage the accepted `review.md` and apply `transition C4.2 reviewed --expect implemented --review .superpowers/sdd/2026-12-27-c4-2-conformance-corpus/review.md`.
- [ ] Record the reviewed HEAD. Run `uv run --offline --frozen --all-groups python .codex/skills/hygiene/scripts/hygiene.py --keep-artifacts` once on the settled candidate. Record the quality, docs, audit and exact wheel and sdist results. Record the manifest, companion and both archive digests externally. Verify `site/contracts/conformance/v1-context.json` and each published v1 file against the reviewed bytes after the strict docs build. Use the documented site output directory when overriding `site_dir`.
- [ ] Outside the repository create a disposable environment with `uv venv --offline --python 3.12.16 <venv>` then `uv pip install --offline --no-deps --python <external-python> <retained-wheel>`. Run `<external-python> <absolute-worktree>/tools/installed_smoke.py 0.1.0` from there with the environment's scripts directory first on PATH. Obtain the installed manifest path via importlib.resources and run `<external-python> -I -m xplane_fdau.conformance <installed-manifest>`. Compare IDs, case counts, all results, resource bytes and digests against the recorded source run. Require status 0 and no checkout imports.
- [ ] Copy only `tests/test_conformance_context.py` and the published `v1-context.json` into that external directory as `test_conformance_context.py` and `v1-context.json`. Keep fixture construction helpers outside the consumer test. From that directory run `<external-python> test_conformance_context.py <installed-manifest> v1-context.json`. Use a clean import path and confirm `xplane_fdau.__file__` resides in the external environment. Require exactly the 16 matching IDs from the source run. Keep these results separate from the v1 result document.
- [ ] Record HEAD, environment, status, manifest and archive digests, case matrix, fixture preimages, companion digest, all 16 contextual outcomes, protocol mutations and external execution in `verification.json`. Stage that file and four verification receipts `gate-1.md` through `gate-4.md` by exact path with `git add -f -- <file>`. For N = 1 through 4, separately apply `record-gate C4.2 N --expect-open --evidence .superpowers/sdd/2026-12-27-c4-2-conformance-corpus/gate-N.md` using the preview rule. Confirm 4/4.
- [ ] Under local commit authority, commit the evidence and reviewed plan updates as `docs: record C4.2 conformance evidence and review`. Check `git ls-tree -r --name-only HEAD -- .superpowers/sdd/2026-12-27-c4-2-conformance-corpus`, compare committed bytes to index and checkout, then preview and apply `transition C4.2 verified --expect reviewed`. Reconcile the selected release record in `BACKLOG.md` with C4.2 verified and C4.3–C4.4 remaining. Proposed commit `docs: close C4.2 and reconcile the first release scope`.
- [ ] Check `git diff --check`, `git status -sb`, backlog `audit` and `next`. Require zero findings, C4.2 verified at 4/4 and `wait`. Confirm the reviewed technical inputs match and retain evidence for local integration selection.

## Plan audit

Line numbers refer to the [governing specification](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) and `BACKLOG.md` at the planning base.

| Design lines | Backlog lines | Intent to scope |
| --- | --- | --- |
| 175–186, 1544–1557, 1962 | 376 | Aligned. Five families each cover three dispositions. |
| 1559–1565, 1598–1606, 1963 | 377 | Aligned. Every rejected input pins the leaf class and JSON Pointer. |
| 1527–1532, 1555–1574, 1964 | 378 | Aligned. Success pins bytes and digest across all mirrors and artifacts. |
| 336–397, 1696–1735, 1965–1966 | 379–380 | Aligned. Numeric, Unicode, timing, ordering, lineage and reference evidence includes semantic checks. |
| 1581–1617 | 179, 376–380 | Aligned. The shared result protocol executes the cases and exposes mismatches. |

| Backlog gate | Scope to plan and receipt | Assessment |
| --- | --- | --- |
| 1 | Tasks 1–3, exact manifest, 15 cells, independently counted results, source and installed run in gate-1 | Aligned |
| 2 | Tasks 2–3, six leaf classes, exact pointers including root and escapes, wrong rejection and unexpected acceptance in gate-2 | Aligned |
| 3 | Tasks 2–4, literal input/output tokens, independently pinned preimage and file digests, fresh sample control, three trees, archives and isolated wheel in gate-3 | Aligned |
| 4 | Tasks 3–4, six domains, early/equal/late receipts, precedence control and 16 portable context expectations with exact outcomes in gate-4 | Aligned |

**Planning verdict:** The revised tasks address the three review findings. Gate 3 requires independent byte checks and gate 4 requires the complete context table in addition to the wire results. Approval is recorded above. Acceptance requires execution evidence.
