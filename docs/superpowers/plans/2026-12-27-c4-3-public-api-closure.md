# C4.3 Public API and contract documentation closure implementation plan

- **Governance:** active
- **Status:** completed
- **Date:** 2026-12-27
- **Roadmap child:** `C4.3`
- **Source specification:** `docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md`
- **Approval:** 2026-12-27 — Jeff approved the C4.3 plan in chat with “plan approved”. Direct execution with independent final review.
- **Completion evidence:** `.superpowers/sdd/2026-12-27-c4-3-public-api-closure/completion.md`

> **For agentic workers:** After approval use `superpowers:subagent-driven-development` or `superpowers:executing-plans` as selected. Track the steps with checkboxes.

**Goal:** Give Python consumers a checked way to encode owned models, obtain validated hashes and pin exact references, with executable examples for all four operations.

**Architecture:** [ADR-0001](../../architecture/ADR-0001-002-canonical-operations.md) places `xplane_fdau.canonical` above the four semantic packages. The module dispatches on exact types and reuses each owner's wire projections. Primitive encoding and model construction remain independent of this module.

**Tech stack:** Python 3.12.16, standard library, unittest, uv, Import Linter and MkDocs.

**Spec:** Read the [parent API](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#public-api-and-errors) and [approved C4.3 amendment](../specs/2026-12-27-c4-3-public-api-closure-design.md). The amendment governs the export exceptions. The parent's C4.3 acceptance section and the extra inward checks in BACKLOG govern delivery.

## Global constraints

- Planning base `00c2aac` includes the architectural approval. Carry the pending C4.3 selection into the approved implementation checkout. Start only with the selected child and clean audit.
- BACKLOG's November 22 decision records an unpublished baseline. There are no local release tags. The finite kernel bundle through C4.4 still targets `0.1.0`, matching project, runtime, lock and changelog. Keep the existing imports, v1 bytes, schema versions, corpus and native APIs stable. C4.4 owns release-candidate review. Leave live acquisition, recording, replay, projection and publication out of this child.
- The single new runtime file is `src/xplane_fdau/canonical.py`. Preserve the Python 3.12 floor and ceiling and empty runtime dependencies. Keep classes and serializers in their existing modules.
- After owner approval, use the project worktree workflow. Run `uv run python .codex/skills/backlog-status/scripts/backlog_status.py audit` and `uv run python .codex/skills/backlog-status/scripts/backlog_status.py next`. Stop on findings. Follow the adapter's preview, audit, target digest and explicit apply for the approved C4.3 plan and each subsequent state. Record the execution method, preserve hooks and stage only each reviewed task and its checklist.
- Use `uv run --locked --all-groups python -m unittest -v` with the module names below at each red and green step. Require the expected assertion or missing feature on red, zero failures and errors on green. Review each task before the next.

## Review focus

1. A re-export in a private initializer can reverse a dependency. Task 1 shows the full offending path.
2. A hostile metaclass can run before model rejection. Task 2 uses traps for hash, equality and field access.
3. The content hash of a definition has a different input from its complete catalog entry. Task 2 verifies both preimages independently.
4. A missing field, enum or nested value can change the canonical bytes. Task 3 checks the entire structural inventory.
5. A checkout can hide a missing wheel module. Task 5 exercises the validated installation externally.

## Before implementation

- [x] After approval, record the owner's plan approval and execution method. Use the adapter's preview with `transition C4.3 planned --expect specified --plan docs/superpowers/plans/2026-12-27-c4-3-public-api-closure.md` and the approved plan status. Verify the reported active child before and after. Enter the execution state with `transition C4.3 in_progress --expect planned` only after updating the plan status to `in_progress`. Repeat the digest safeguards for both commands.

## Task 1 — Prove the dependency direction

**Modify** `tests/test_runtime_import_boundary.py` and `pyproject.toml`. Keep the existing whole-runtime and native delivery checks.

- [x] Add `test_transitive_model_edges` and `test_canonical_is_outermost` using synthetic sources for every negative control in amendment section 3. Require a measurement-to-acquisition violation and an indirect adapter path, plus a legal inward chain and a harmless cycle. Run `tests.test_runtime_import_boundary` to reproduce both omissions.
- [x] Replace the partial direct scan with `_dependency_paths(sources: dict[str, str]) -> list[str]`. Index files including initializers, resolve absolute and relative imports, imported submodules, aliases, re-exports, local and type-only imports. Add package initializer paths. Visit each target once per origin and report the chain. Apply the exact direction table to all four nonempty packages and include the outer module when present. Include negative controls for the root and a helper re-exporting canonical. Keep runtime provider, host, network and external checks.
- [x] Expand the adapter exclusions in Import Linter to all four packages. Run `tests.test_runtime_import_boundary tests.test_public_api` and `uv run --locked --all-groups lint-imports`. Require all controls and the actual graph green. Commit `test: check canonical dependency paths through private modules`.

## Task 2 — Reference factories and cached hashes

**Create** `src/xplane_fdau/canonical.py` and `tests/test_canonical_operations.py`. **Modify** `tests/test_public_api.py`, `tests/test_runtime_import_boundary.py`, `pyproject.toml`, `tools/installed_smoke.py` and `tests/test_installed_smoke.py`.

- [x] Write `test_definition_pins`, `test_record_pins`, `test_seven_hashes` and `test_constructor_hash_is_cached`. Load the five golden documents in the amendment with their owned v1 readers. Check every reference field and compare against the two literal definition pins and three UUIDs. Use the independent bytes in C4.2 for the five records and first catalog entries. Omit only the self-hash of the object being hashed. Independently form the v1 envelopes, pin the four entry and envelope lengths and check SHA-256 for all seven. Modify a valid nested definition and rebuild its catalog to show the enclosing digest changes.
- [x] In `test_owned_construction` check module ownership, class identity, resolved hints and source lookup. Wrap `measurements.models._definition_content_hash` for fresh construction with `tests.test_measurement_definition_io.definition()`. Prove interception once and zero extra calls on repeated helper use. In `test_untrusted_types` use subclasses, lookalikes, spoofed class fields and a metaclass trapping hashing and equality. Check the amendment's root errors and no hook invocation. Reject catalogs as record inputs. Run `tests.test_canonical_operations` and verify the missing module.
- [x] Define these three functions in the new module, using static imports and exact identity branches before any field read. Copy reference fields as specified, select the correct record UUID and return the cached digest on the seven supported types. Raise the prescribed shape error with an empty pointer for other inputs. Export only the three delivered functions in final relative order in this increment.

~~~python
definition_ref(value: MeasurementDefinition | SourceBindingDefinition) -> DefinitionRef
record_ref(value: RawObservation | MeasurementSample | MeasurementFrame) -> RecordRef
compute_content_hash(value: (MeasurementCatalog | SourceBindingCatalog |
                             MeasurementDefinition | SourceBindingDefinition |
                             RawObservation | MeasurementSample |
                             MeasurementFrame)) -> str
~~~

- [x] Include canonical in the installed module inventory and adapter exclusions. Add the prohibition on every inward package reaching the new module in Import Linter. Test module-first and family-first imports in fresh processes and the temporary three-operation surface. Run `tests.test_canonical_operations tests.test_public_api tests.test_runtime_import_boundary tests.test_installed_smoke tests.test_measurement_definition_io` and `uv run --locked --all-groups lint-imports`. Commit `feat: build canonical references and return validated hashes`.

The exact model sets are MeasurementDefinition, SourceBindingDefinition for definitions and RawObservation, MeasurementSample, MeasurementFrame for records. The latter use `observation_id`, `sample_id`, `frame_id` respectively. Test every wrong helper/model pair for `ContractShapeError` at the empty path. Each loader receives one of `measurement_catalog.json`, `source_binding_catalog.json`, `raw_observation.json`, `measurement_sample.json`, `measurement_frame.json` from the C4.2 canonical directory. Construct both references with keywords.

## Task 3 — Serialize the 46 owned models

**Modify** `src/xplane_fdau/canonical.py`, `tests/test_public_api.py`, `tests/test_canonical_operations.py`. **Create** `tests/test_canonical_models.py`.

- [x] Write `test_family_documents` and `test_entry_bytes`. Compare the five complete outputs with the corresponding C4.2 canonical files and public versioned dumpers. Use the first entry of each golden catalog including its hash and a final LF. Verify the entry digest differs from the family envelope digest. Pin the real-number vector and a changed nested value. Run `tests.test_canonical_operations` to observe the missing byte operation.
- [x] In `test_owned_structural_inventory` pin literal bytes for each public frozen dataclass. Use `tests.frame_validation_support.frame_case()` for a linked frame and existing family builders for omitted and variant cases. Compare the independently enumerated classes with the exact 20/9/8/9 inventory. Include quoted UTC at nine decimals, empty algorithm parameters, variant tags, omitted optionals, nested hashes and standalone vocabularies. In `test_legacy_byte_paths` run the existing twelve supported timing/value models and dictionary tests through both encoders. Compare malformed error classes, pointers and messages, including depth and non-NFC values. Reuse the hostile controls. Run `tests.test_canonical_models` for red.
- [x] Implement `canonical_bytes(value: object) -> bytes` with static identity branches. Complete documents use their respective public `dumps_*_v1`. Entries use full owning projections including their own hash. Encode nested wire values with `contracts.canonical_json._encode_document`. Reuse the existing private projection functions from these owner files, all under `src/xplane_fdau/`.

| Area | Projection owners |
| --- | --- |
| Shared references and provenance | `contracts/identity.py`, `contracts/provenance.py` |
| Measurement support and entry | `measurements/_definition_io.py` |
| Source binding support and entry | `bindings/_model_io.py` |
| Acquisition components | `acquisition/_raw_wire.py`, `acquisition/_sample_wire.py` |

- [x] Delegate the twelve previously accepted model types and exact data dictionaries to `contracts.canonical_bytes`. Raise `CanonicalJSONError` at the root for all other inputs. Never look up the caller's type in a mapping or run a foreign hook. Pin the new module's exact order, the fourteen existing owner rows with approved exceptions, signatures, evaluated annotations and absence of root leakage in `test_canonical_exports`. Keep both legacy paths bound to one function distinct from the wider encoder.
- [x] Run `tests.test_canonical_models tests.test_canonical_operations tests.test_public_api tests.test_canonical_json tests.test_conformance_corpus tests.test_runtime_import_boundary`. Commit `feat: encode complete documents and owned nested values`.

In the hostile-object cases assert byte rejection raises `CanonicalJSONError` at the empty path, with no field or metaclass calls. For both old imports require the new helpers to remain absent in the identity and primitive submodules as well. Use a deliberate export-order mutation to prove the inventory test detects permutations.

## Task 4 — Publish the example and protect the native surface

**Modify** `README.md`, `docs/index.md`, `mkdocs.yml`, `tests/test_documentation.py`, `docs/reference/measurement-catalogs.md`, `docs/reference/source-binding-definitions.md` and `docs/reference/source-binding-catalogs.md`. **Create** `docs/reference/canonical-contracts.md` and `docs/reference/canonical-api.md`.

- [x] Replace the temporary C4.3 wording assertion with `test_canonical_walkthrough` and `test_canonical_reference`. Extract the designated published Python blocks and run them in clean namespaces. Assert the copied pin fields, the catalog dump comparison, validated hash, and identical bytes for the shared parameter input. Reject a broken import or mismatched printed result. Run `tests.test_documentation` and observe the missing examples.
- [x] Add both pages to navigation. Link them from README and the site home. Use an offline synthetic catalog plus observation, with public imports and expected results for all four helpers. Show when to keep the narrower import and when to change it. Remove the deferrals in all three existing guides. Link public I/O, error, validation and schema references. Give a consequence for each of the six distinctions in amendment section 4 and review the rendered pages.
- [x] Run `tests.test_documentation tests.test_public_api`, `uv run --locked --all-groups python -m unittest discover -s tests -t . -p "test_fdr*.py"`, `uv run mkdocs build --strict` and `uv run python tools/quality.py docs`. Verify `git diff --exit-code a56e84d -- src/xplane_fdau/formats src/xplane_fdau/sinks docs/reference/native-fdr.md docs/usage/native-fdr.md` has empty output. Require green regression tests, valid navigation and a clean strict build. Commit `docs: demonstrate canonical evidence and compatibility`.

Use the wheel's `importlib.resources` inventory from the existing smoke runner. Require the installed model, helper and fixture paths to resolve inside that single installation. The digest and complete expected wire bytes must come from the reviewed vectors.

## Task 5 — Verify the installed module and four gates

**Modify** `tools/installed_smoke.py` and `tests/test_installed_smoke.py`. Reconcile `BACKLOG.md` at authorized child closeout. Record the independent review and four gate results under `.superpowers/sdd/2026-12-27-c4-3-public-api-closure/` per the adapter.

- [x] Write `test_installed_canonical_operations`. Require the helper smoke to run in the real smoke flow after inventory. Omit the module, change a copied reference field, flip one byte and return the wrong digest in isolated controls. Each must fail independently. Run `tests.test_installed_smoke` for red.
- [x] Define and invoke `smoke_canonical_operations() -> None` in the existing standalone smoke tool. Read the installed v1 resources from the checked package directory and exercise the inventory, both encoder paths, all document families, two entries, reference fields and seven hashes. Require identical source and installed results. Exercise fresh imports from the installation. Keep checkout-only helpers outside the smoke tool.
- [x] Run `tests.test_installed_smoke tests.test_release_tool tests.test_schema_inventory tests.test_conformance_corpus tests.test_public_api`. Run `uv run --locked --all-groups ruff check src/xplane_fdau/canonical.py tools/installed_smoke.py tests`, `uv run --locked --all-groups ruff format --check src/xplane_fdau/canonical.py tools/installed_smoke.py tests` and `uv run --locked --all-groups ty check`. Commit `build: exercise the canonical surface in the installed distribution`.
- [x] Request independent whole-candidate review. Fix findings with regression proof. Record the settled HEAD and run `uv run --offline --frozen --all-groups python .codex/skills/hygiene/scripts/hygiene.py --keep-artifacts` once there. Require green included quality, docs, audit and inventory checks. Preserve both validated archive names and digests. Outside the checkout use `uv venv --offline --python 3.12.16 <env>` then `uv pip install --offline --no-deps --python <env-python> <validated-wheel>`. With the environment first on PATH run `<env-python> <worktree>/tools/installed_smoke.py 0.1.0`. Require zero exit and wheel-only origins.
- [x] Compare the real dependency paths with ADR-0001. Correct any drift before gate claims. Record exports and installed behavior for gate 1, executable examples and the strict site for gate 2, native comparison and tests for gate 3, and runtime controls and import checks for gate 4. Attach committed evidence and use the guarded lifecycle in order. At verified closeout update the release record through C4.3 with C4.4 pending. Re-run audit and next. Keep release and publication decisions separate.

## Planning review

### Decision to scope

| Decision | C4.3 scope | Result |
| --- | --- | --- |
| [Model ownership and direction](../../architecture/ADR-0001-002-canonical-operations.md#decision) | [Ownership](../specs/2026-12-27-c4-3-public-api-closure-design.md#2-model-ownership-and-dispatch) and [dependency checks](../specs/2026-12-27-c4-3-public-api-closure-design.md#3-dependency-evidence) | Aligned. The outer module knows the families. The families retain their models. |
| [Import cost and two encoder names](../../architecture/ADR-0001-002-canonical-operations.md#consequences) | [Compatibility cases](../specs/2026-12-27-c4-3-public-api-closure-design.md#compatibility-tests) | Aligned. Existing callers can keep the smaller import and its original behavior. |

### Scope to tasks

| Authority | Work and check | Result |
| --- | --- | --- |
| Amendment §§1–2, backlog gate 1 | Tasks 2–3 check signatures, exact references, all 46 structural cases and seven hashes. Task 5 checks the installed surface. | Aligned |
| Amendment §4, backlog gate 2 | Task 4 runs the example and checks the strict site and all six distinctions. | Aligned |
| Amendment §4, backlog gate 3 | Task 4 compares native files with the C4.2 revision and runs the native regressions. | Aligned |
| Amendment §3 and BACKLOG additional paths, gate 4 | Tasks 1–2 exercise forbidden and permitted paths, fresh import order and the static runtime scan. | Aligned |

**Planning verdict:** PASS for coverage. The review found no missing work or work beyond the approved scope. Execution evidence remains pending.
