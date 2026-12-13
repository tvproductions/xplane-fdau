# C3.4 Measurement-frame record and schema implementation plan

- **Governance:** active
- **Status:** completed
- **Date:** 2026-12-13
- **Roadmap child:** `C3.4`
- **Source specification:** `docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md`
- **Approval:** 2026-12-13 — Jeff / tvproductions approved the revised plan, direct execution and independent review in chat.
- **Completion evidence:** `.superpowers/sdd/2026-12-13-c3-4-measurement-frame/completion.md`

> **For agentic workers** — Implement the approved plan with `superpowers:subagent-driven-development` or `superpowers:executing-plans`, according to the selected execution method. Track steps with checkboxes.

**Goal** — Deliver the immutable version-1 measurement frame, lossless interchange for its embedded records, and its published and packaged schema.

**Architecture** — Acquisition owns the frame model and its four versioned I/O functions. Reuse the sample, observation and timing wire projections and compose their existing validation stages across the enclosing document. Ship the same closed Draft 2020-12 schema in the package and documentation.

**Tech stack** — Python 3.12.16, uv 0.13.6, standard-library-only runtime, `unittest`, Ruff, ty and the existing development-only `jsonschema` validator.

**Spec** — [Measurement frame](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#measurement-frame), [public API and errors](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#public-api-and-errors), [schemas](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#schema-and-conformance-corpus), [C3.4 gates](https://github.com/tvproductions/xplane-fdau/blob/1dbe19af224aa9213ef2c672ad79914e65bc2b51/BACKLOG.md#c34--measurement-frame-record-and-schema) and [scope amendment](../../architecture/xplane_fdau_core_scope_amendment.md).

## Global constraints

- The frame family is `https://tvproductions.github.io/xplane-fdau/contracts/measurement-frame`, with integer `schema_version` of `1`. Omit absent optionals. Hash the canonical UTF-8 document including one final LF and excluding only the root self-hash. Retain all nested record hashes in that preimage.
- C3.4 enforces the frame's own acquisition instant, reference-only sample lineage and sorted sample encoding. Every sample observation reference must name an observation UUID in the frame at construction and load. Extra unreferenced observations retain their arrival order. C3.5 owns `validate_frame`, identity uniqueness across members, exact UUID/family/version/hash resolution, derivation closure, member/session/stream/epoch agreement and receipt/evaluation timing compatibility. Test the C3.4 ordering rule at construction and load, as the design requires, so C3.5 can rely on the same order without sorting input in place.
- A frame can record a declared acquisition instant with no evidence. Keep both required arrays as `samples: []` and `observations: []` on the wire. The frame UUID, producer, session, stream, epoch, sequence and host-monotonic instant remain required. Omit both UTC and its anchor when correlation is unavailable. An empty frame makes no continuity claim.
- Preserve standalone raw and sample formats, diagnostics and public APIs, including the inline observation variant of standalone samples. C4 owns the cross-family inventory, corpus, `record_ref`, generic model hash/byte dispatch and API documentation closure. Acquisition engines, native FDR projections and simulator I/O sit outside this plan.
- The runtime imports only the standard library and `xplane_fdau` on Python `>=3.12,<3.13`. Keep the root namespace version-only. The tests may use development tools and synthetic data from `tests/`.

## Planning baseline and release scope

The December 13 planning baseline is `1dbe19af224aa9213ef2c672ad79914e65bc2b51` on `main`. The C3.3 closeout records no published baseline and the existing pending target `0.1.0`. [Selected release scope](https://github.com/tvproductions/xplane-fdau/blob/1dbe19af224aa9213ef2c672ad79914e65bc2b51/BACKLOG.md#selected-first-release-scope-and-version-decision--2026-11-22)

M0, B1.1 and C1.1–C3.3 are verified. The six remaining children are C3.4 through C4.4. C3.4 adds a version-1 family without changing the existing wire contracts or creating a published-client migration. Metadata, runtime version, lock metadata and CHANGELOG use `0.1.0`. Add the frame entry to the unreleased changelog when implementing. Acquisition, recording and replay, and projection with G1 retain their later bundles. Standards, FDM/FOQA, external adoption and T3.1 remain outside these bundles. C4.4, the Python 3.12 source and installed-artifact checks, applicable STRICT evidence and separate publication approval govern the initial release.

## File map

| Files | Responsibility |
| --- | --- |
| `src/xplane_fdau/acquisition/models.py`, `_frame_validation.py`, `_frame_wire.py` | Frozen frame model, frame-local validation and explicit wire projection |
| `src/xplane_fdau/acquisition/_frame_io.py`, `_sample_io.py`, `io.py`, `__init__.py` | Compose staged reading and expose the versioned public API |
| `src/xplane_fdau/schemas/measurement-frame-v1.schema.json`, `docs/schemas/measurement-frame-v1.schema.json` | Byte-identical closed schema and documentation resource |
| `tests/measurement_frame_support.py`, `tests/test_measurement_frame.py`, `tests/test_measurement_frame_io.py`, `tests/test_measurement_frame_schema.py`, `tests/test_public_api.py` | Shared fixtures, frame contracts and export checks |
| `tools/installed_smoke.py`, `tests/test_installed_smoke.py`, `CHANGELOG.md` | Installed entry point, import inventory and release note |

## Review focus

1. Arrival order can differ from sequence and UUID order. Task 2 pins both output order and its effect on the frame hash.
2. An anchor can describe the right clock at the wrong reading. Task 1 rejects that case and checks nanosecond UTC round-trip with uncertainty.
3. Standalone sample shape permits inline lineage and a reference can name a missing observation. Tasks 1–3 check the frame-specific lineage shape and Tasks 1–2 check UUID membership while preserving standalone behavior.
4. Rehashing a frame can hide stale member hashes from a root-only hash check. Task 2 tests both nested families and cross-tier error precedence.
5. A schema assembled from shared definitions can accidentally admit extra child properties or resolve over the network. Task 3 pins closure, role-specific sample lineage, local-only references and installed resource lookup.

## Task 1 — Model the frame and its acquisition instant

**Files** — Create `src/xplane_fdau/acquisition/_frame_validation.py`, `src/xplane_fdau/acquisition/_frame_wire.py`, `tests/measurement_frame_support.py` and `tests/test_measurement_frame.py`. Modify `src/xplane_fdau/acquisition/models.py`, `src/xplane_fdau/acquisition/__init__.py` and `tests/test_public_api.py`.

**Interfaces** — Add a frozen, slotted, keyword-only `MeasurementFrame`, with the following constructor order:

```python
MeasurementFrame(
    *, contract_family: str, schema_version: int, frame_id: str,
    producer: ProducerIdentity, session_id: str, stream_id: str, epoch_id: str,
    sequence: int, acquisition_clock: ClockDomain, acquisition_reading: ClockReading,
    samples: Sequence[MeasurementSample], observations: Sequence[RawObservation],
    acquisition_utc: UtcInstant | _Missing = _OMITTED,
    acquisition_anchor: ClockAnchor | _Missing = _OMITTED,
    limitations: Sequence[str] | _Missing = _OMITTED,
)
```

The read-only `content_hash: str` is computed. The semantic validation order places `acquisition_utc` and `acquisition_anchor` immediately after `acquisition_reading`, before `samples` and `observations`. Append the model after `MeasurementSample` in both export lists. `_measurement_frame_wire(value: MeasurementFrame, *, include_hash: bool = True) -> dict[str, object]` and `_validate_frame_fields(fields: Mapping[str, object], phase: int, *, wire: bool = False) -> None` serve Tasks 1 and 2. The latter owns frame-local fields and cross-field checks; Task 2 supplies validation for complete child wire records.

- [x] Add `frame_wire()` in `tests/measurement_frame_support.py` using the independent raw and sample fixture builders. Use frame UUID `uid(9)`, acquisition reading `12_000_000` ns on `uid(6)` and UTC `2026-11-22T00:00:00.123456789Z` with `25` ns anchor uncertainty. Use two observations arriving with sequences `7, 2` and two samples ordered by `test.a`, `test.b` with sequences `10, 1`. Give each sample a reference with the embedded observation's exact UUID, family, version and hash. Build independent digests bottom-up using the existing ASCII fixture encoder. Exercise an unreferenced observation in an additional vector.
- [x] Add model tests `test_frame_freezes_sequences_and_keeps_empty_distinct_from_omitted` and `test_frame_clock_and_anchor_require_one_instant`. Assert that input sequence mutation cannot change either tuple or the hash. Accept empty sample and observation tuples, and preserve explicitly empty limitations and their different digest from omitted limitations. Exercise sequence `0` and `2**63 - 1` and reject a Boolean, negative or out-of-range value. Reject mismatched producer instance at `/acquisition_clock/producer_instance_id`, the wrong clock kind at `/acquisition_clock/kind`, a different reading domain at `/acquisition_reading/clock_domain_id`, and an unmatched anchor UTC or monotonic reading at `/acquisition_anchor/utc` or `/acquisition_anchor/monotonic_reading`. For one optional partner missing, report that partner's path. Assert the supplied frame ID and family are retained where recoverable.
- [x] Add `test_frame_preserves_arrival_and_checks_sample_order` and `test_frame_sample_lineage_requires_an_embedded_observation_id`. Use a table of adjacent sample pairs to exercise measurement ID, measurement revision, binding ID, binding revision, sample sequence and sample UUID in that priority order. Each descending pair fails at `/samples/1`; a positive example uses two binding IDs for one measurement. The constructor rejects inline lineage at `/samples/0/observation_lineage/0/kind` and a missing observation UUID at `/samples/0/observation_lineage/0/observation_ref/record_id`. Assert `ContractValidationError` and the frame's identity. Check that an extra observation stays in its arrival position. Test required owned sequence elements, the inclusive `65535` member count and `65536` rejection at the array path in the shape phase, and limitations in the order `("z", "a")` with duplicate rejection at the second entry. Use repeated shape-valid entries in the size check so the fixture need not construct 65,535 full hashed models.
- [x] Run `uv run --locked --all-groups python -m unittest tests.test_measurement_frame tests.test_public_api -v`. Confirm RED for the missing model/export, then for the new invariant assertions.
- [x] Implement the model, projection and validator. Reuse owned timing and producer projections, the record hash helper and the raw ordered-limitations rule (up to 256 unique `NfcText(1024)` entries). Freeze accepted sequences to tuples and preserve their order. Validate bounds and nested types before field semantics. Compare adjacent sample keys using textual IDs and numeric revisions/sequence, without using reference hashes as sort fields. Build one lookup set from the observation UUIDs, then check reference-only lineage and UUID membership in sample and lineage index order. Keep the observation tuple intact. Use exact `ClockReading` and `UtcInstant` values for the anchor comparison. Omit absent optionals in the projection and cache the hash of its validated fields.
- [x] Rerun the Task 1 command plus `tests.test_measurement_sample tests.test_raw_observation tests.test_contract_timing`. Run the static checks below. Stage only Task 1 paths and commit `feat: model canonical measurement frames` with hooks enabled.

## Task 2 — Add staged binary interchange

**Files** — Create `src/xplane_fdau/acquisition/_frame_io.py` and `tests/test_measurement_frame_io.py`. Modify `src/xplane_fdau/acquisition/_sample_io.py`, `src/xplane_fdau/acquisition/io.py`, `src/xplane_fdau/acquisition/__init__.py` and `tests/test_public_api.py`.

**Interfaces** — Publish these functions through `acquisition.io` and `acquisition`, after the sample I/O exports:

```python
load_measurement_frame_v1(binary_file: BinaryIO, *, source: str = "<memory>") -> MeasurementFrame
loads_measurement_frame_v1(data: str | bytes, *, source: str = "<memory>") -> MeasurementFrame
dump_measurement_frame_v1(value: MeasurementFrame, binary_file: BinaryIO) -> None
dumps_measurement_frame_v1(value: MeasurementFrame) -> bytes
```

The private reader is `_read_measurement_frame(data: str | bytes, *, source: str) -> MeasurementFrame`. Extend sample `_shape_fields` and `_verify_hashes` with `*, path: str = ""` so standalone sample callers preserve their current behavior and frame errors carry the enclosing path. Reuse the existing raw validation, ordering, hash and construction functions with the frame path.

- [x] Add `test_round_trip_keeps_both_orders_and_embedded_hashes` and `test_empty_frame_round_trips_its_acquisition_instant`. Sign the Task 1 frame with the independent ASCII JSON fixture encoder. Assert exact frame digest, bytes equality including the final LF, equality after round trip through bytes, indented text and a binary stream, and the same nested hashes and reference pins after loading. Swap the observations and re-sign to prove the arrival order changes the frame hash. Include anchored, unanchored and explicitly empty limitations variants. For the empty, unanchored frame assert both arrays are present and empty, both UTC properties are absent, and frame identity, producer, clock and reading survive reconstruction with byte-identical re-dumping. Re-sign descending samples and inline lineage to show that a valid hash cannot make either acceptable. Remove the observation referenced by the first sample, re-sign the frame, and expect `ContractValidationError` at `/samples/0/observation_lineage/0/observation_ref/record_id` with the caller's source and frame identity.
- [x] Add `test_rehashed_frame_still_checks_member_hashes` and `test_rejection_honors_whole_document_validation_order`. Mutate a valid member while leaving its digest stale, then independently rehash the frame. Expect `/samples/0/content_hash` or `/observations/0/content_hash`; a valid member set with a stale frame hash fails at `/content_hash`. With faults in both arrays, assert sample-first hash diagnostics; within one array, assert increasing index. Pair a late nested duplicate with early integer overflow, a future root version with bad member shape, a later missing member property with an earlier invalid numeric domain, and a stale digest with wrong frame anchor UTC. Assert exact error class, path, source and recoverable frame identity, parser line/column only for parser faults, and zero model constructor calls on rejected documents. Include wrong embedded family/version, Boolean versions, string and real number lookalikes, and a parameter tree reaching the frame-wide depth limit.
- [x] Add `test_frame_streams_preserve_ownership_and_detect_no_progress`. Exercise nonseekable binary reads, text stream rejection, short writes, streams reporting `0` or `None`, a wrong dump model and propagated I/O errors. Assert streams remain open and wrong models emit no bytes. Update the exact owner export lists in the API tests.
- [x] Run `uv run --locked --all-groups python -m unittest tests.test_measurement_frame_io tests.test_public_api -v`. Confirm RED for the missing I/O functions and the intended invalid-input assertions.
- [x] Implement one lexical parse and root envelope dispatch. At the shape stage validate the full frame and both child arrays in semantic order, threading prefixes such as `/samples/0` and `/observations/0`. Treat embedded family/version literals as shape. Compose the existing sample/raw ordering and preserve ordered object-parameter traversal. Then materialize the canonical domain once from the whole tree so the 64-container limit applies across parent and child, and compute child self-hash checks before the enclosing hash in sample-then-observation order. Apply local semantics in frame field order, including child validators and the shared frame-only rules for reference representation and UUID membership, then construct typed frame and members. Preserve the root frame context in re-raised errors and keep sample-only calls unchanged. Share `_read_binary` and `_write_binary` with the previous I/O functions.
- [x] Rerun the Task 2 command plus `tests.test_measurement_frame tests.test_measurement_sample_io tests.test_raw_observation_io tests.test_contract_timing_io`. Run static checks. Stage only Task 2 paths and commit `feat: load and dump measurement frame v1 records` with hooks enabled.

## Task 3 — Ship and verify the mirrored frame schema

**Files** — Create `src/xplane_fdau/schemas/measurement-frame-v1.schema.json`, `docs/schemas/measurement-frame-v1.schema.json` and `tests/test_measurement_frame_schema.py`. Modify `tools/installed_smoke.py`, `tests/test_installed_smoke.py` and `CHANGELOG.md`.

**Interfaces** — Schema `$id` is `https://tvproductions.github.io/xplane-fdau/schemas/measurement-frame-v1.schema.json`. The instance requires `contract_family`, `schema_version`, `frame_id`, `producer`, `session_id`, `stream_id`, `epoch_id`, `sequence`, `acquisition_clock`, `acquisition_reading`, `samples`, `observations` and `content_hash`. Only `acquisition_utc`, `acquisition_anchor` and `limitations` are optional. `smoke_measurement_frame() -> None` runs through the existing installed smoke command.

- [x] Add `test_frame_schema_identity_and_nested_shared_defs` and `test_frame_schema_enforces_only_the_declared_shape`. Assert exact root keys/properties, Draft 2020-12 validity, canonical bytes, local `$ref` only, no defaults and byte identity with the documentation copy. Compare overlapping named definitions with all shipped siblings. Use the independently signed populated and empty, unanchored fixtures to assert schema/runtime acceptance. In the empty vector remove each required array in turn and assert shape rejection at the missing array. Reject extra properties in both embedded families, inline sample lineage, wrong embedded family/version, missing sample or observation fields, `null`, the non-host clock role and arrays of 65,536 members. Show that a stale root hash, a re-signed sample order error and a re-signed frame with a missing observation target pass JSON Schema shape and fail runtime validation with their exact paths.
- [x] Extend `tests/test_installed_smoke.py` to require the smoke call, check that an unavailable or wrong schema fails it, and extend its exact module inventory with `_frame_io`, `_frame_validation` and `_frame_wire`. Exercise one packaged positive round trip and a nested stale hash wrapped in a freshly signed frame. Run `uv run --locked --all-groups python -m unittest tests.test_measurement_frame_schema tests.test_installed_smoke -v` and confirm the missing schema and smoke fail.
- [x] Add the closed frame schema. Embed the complete raw and sample schemas as local definitions, retaining their required fields, closure and common subtrees unchanged. Add a frame-specific sample role constraining `observation_lineage` items to the reference variant without narrowing the standalone sample schema. Use a frame-specific `host_monotonic` clock role. Leave paired optional timing values, ordering, hash verification and observation UUID membership to runtime validation. Serialize the packaged schema once and copy its bytes to `docs/schemas/`. Add the installed smoke using existing synthetic observation/sample construction and `importlib.resources.files("xplane_fdau.schemas")`; check both canonical bytes and schema identity without adding a runtime schema validator. Record the frame model, versioned interchange and schema in the unreleased changelog.
- [x] Rerun the Task 3 command plus `tests.test_measurement_sample_schema tests.test_raw_observation_schema tests.test_source_binding_catalog_schema tests.test_measurement_catalog_schema`. Run static checks and `uv run --locked --all-groups mkdocs build --strict`. Stage only Task 3 paths and commit `feat: ship and verify the measurement frame schema` with hooks enabled.

## Execution and acceptance evidence

- [x] After plan approval and execution-method selection, establish the feature worktree using the repository's Superpowers workflow. Register the approved plan and advance selection and lifecycle through previewed digest-guarded backlog mutations. Record gate receipts only when their evidence passes.
- [x] On each task run `uv run --locked --all-groups ruff check <changed-python-paths>`, `uv run --locked --all-groups ruff format --check <changed-python-paths>` and `uv run --locked --all-groups ty check` in addition to the task's focused unittest commands. Record the RED cause and GREEN results, and keep hooks enabled.
- [x] Obtain an independent whole-branch review scoped to this plan, approved design and backlog gates. Reproduce behavior findings test-first, verify the corrections and resolve findings before final verification.
- [x] Measure frame construction, `dumps_measurement_frame_v1` and `loads_measurement_frame_v1` separately on Python 3.12.16 with `time.perf_counter_ns`. Use synthetic frames with 1, 32 and 256 samples and matching complete observations. Construct the member records and load inputs before timing, warm each operation once, and record the median of five measured calls per operation, along with canonical byte size and the candidate revision. Treat these observations as implementation evidence. The format's array bound does not specify a latency or throughput requirement.
- [x] Run `uv run --offline --frozen --all-groups python .codex/skills/hygiene/scripts/hygiene.py` once on the stable candidate. The shipped schema triggers full offline hygiene, which includes the normal quality checks, docs, backlog and validated external artifacts. Use the verified artifact pair if retained. Otherwise build a fresh pair with `uv build --offline --no-sources --out-dir <new-external-directory>`, then run `uv run --locked --all-groups twine check --strict <wheel> <sdist>` and `uv run --locked --all-groups python tools/release.py check-dist <new-external-directory>`. Record candidate identity and artifact hashes.
- [x] Create a fresh external Python 3.12.16 environment with `uv venv --offline --python 3.12.16 <external-venv>`. Install the checked wheel with `uv pip install --offline --no-deps --python <external-python> <wheel>` and run `<external-python> <absolute-path-to-tools/installed_smoke.py> 0.1.0` from outside the checkout. Require installed import origins, the packaged frame schema, dependency-free metadata, and the canonical and native FDR checks. Close the four gate receipts and reconcile the release scope. Use the project integration decision and, if selected, the exact fast-forward procedure.

| C3.4 gate | Executable evidence |
| --- | --- |
| 1. Frame identity, acquisition instant, samples, observations, producer and limitations round-trip | Tasks 1 and 2, including anchor and omission cases |
| 2. Complete raw observations preserve arrival order | Task 2 signs both observation orders and checks nested values, hashes and arrival order |
| 3. Samples preserve canonical order and use frame-local observation references | Tasks 1 and 2 pin order and reference shape, reject a reference to a missing observation UUID and preserve unreferenced arrival evidence |
| 4. Version-1 schema matches runtime shape and canonical hash | Task 2 independently signs the frame and tests nested digests; Task 3 checks schema parity, shape and installation |

## Plan audit

| Intent to scope | Verdict | Evidence |
| --- | --- | --- |
| Preserve an immutable acquisition snapshot with distinct sample and arrival orders | Aligned | [Frame design](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#measurement-frame) and C3.4 gates 1–3 |
| Deliver versioned interchange and schema without broadening the runtime boundary | Aligned | [Public API](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#public-api-and-errors), [schema policy](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#schema-and-conformance-corpus) and C3.4 gate 4 |
| Keep graph, catalog and cross-record timing validation in the dedicated closure child | Aligned | [C3.5 gates](https://github.com/tvproductions/xplane-fdau/blob/1dbe19af224aa9213ef2c672ad79914e65bc2b51/BACKLOG.md#c35--frame-closure-canonical-ordering-and-validation) |

| Scope to plan | Verdict | Evidence |
| --- | --- | --- |
| Constructor invariants and strict round trip with distinct array semantics | Aligned | Tasks 1–2, frame-local controls and the independently signed fixture |
| Compatible sample/raw validation and a closed local schema | Aligned | Tasks 2–3, version checks, nested precedence regressions and schema agreement tests |
| Built and installed evidence with current release accounting | Aligned | Task 3, execution and acceptance evidence, and planning baseline |

**Verdict** — PASS for planning alignment. The constructor and loader enforce order, reference representation and observation UUID membership in this child. C3.5 verifies identity uniqueness, exact pin resolution and timing relationships among members. Jeff approved the plan for implementation. Delivery evidence is recorded at closeout.
