# C4.1 Schema resource parity and version inventory implementation plan

- **Governance:** active
- **Status:** completed
- **Date:** 2026-12-26
- **Roadmap child:** `C4.1`
- **Source specification:** `docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md`
- **Approval:** 2026-12-26 — Jeff approved the corrected plan in chat. Direct execution with independent review.
- **Completion evidence:** `.superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/completion.md`

> **For agentic workers:** After approval, use `superpowers:executing-plans` or `superpowers:subagent-driven-development` as selected. Track steps with checkboxes.

**Goal:** Prove that the five version-1 contract schemas have the right identities and bytes from source through installation. Catch an extra family even when every expected file still passes its individual tests.

**Architecture:** Use a single private inventory in the existing standalone wheel smoke tool. Pin its expectations independently in source tests. Compare documentation bytes in the checkout and reuse the release tool's exact archive checks. Keep the installed probe runnable from outside the checkout with the standard library alone.

**Stack:** Python 3.12.16, uv 0.14.0, `unittest`, `importlib.resources`, Ruff and ty.

**Authority:** [Contract families and versions](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#contract-families-and-versions), [schema rules](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#schema-and-conformance-corpus) and [four C4.1 gates](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#c41-schema-resource-parity-and-version-inventory).

## Global constraints

- Plan from local `main` at `206259c`. C3.5 is verified. Keep the C4.1 row at `specified` with four open gates until approval. Run the guarded backlog commands from the worktree root.
- Preserve the five schema pairs, record loaders, wire bytes, public exports and empty runtime dependencies. Keep the existing family-specific validation and installed behavior checks. Schema inspection belongs to development tooling.
- The native FDR configuration has its own package and documentation copy. Provider adapters, standards implementations, the C4.2 corpus, C4.3 API documentation and C4.4 release acceptance are outside this change.

### First release

The [selected scope](https://github.com/tvproductions/xplane-fdau/blob/206259c76375fceab6f06b469d000d8d5ac874f5/BACKLOG.md#selected-first-release-scope-and-version-decision--2026-11-22) covers the canonical kernel and the existing FDR kernel. Local and remote tag checks and the GitHub release list were empty on December 26. The unpublished first release stays at **0.1.0** across metadata, runtime, lock and changelog. C4.1 adds verification within the existing v1 contract.

M0, B1.1 and C1.1 through C3.5 are verified. At C4.1 closeout record C4.2 through C4.4 as remaining. Acquisition, recording/replay and projection with G1 belong to later bundles. Release requires C4.4, independent review, supported source and installed proof, applicable STRICT acceptance and separate publication approval.

## Review focus

1. Swapping two documents preserves counts and distinct IDs. Check identity against each path.
2. A duplicate family can disappear during dictionary construction. Check each entry before indexing.
3. JSON `true` and `1.0` compare equal to integer `1` in Python. Require an exact integer.
4. An extra newline can survive a parsed comparison. Compare raw bytes in both directions.
5. A provider file can appear in both source and wheel and pass source-derived archive checks. Pin allowed installed contents independently.

## Before implementation

- [x] After approval, set the plan status to `approved` and record the dated decision and execution method. Preview `transition C4.1 planned --expect specified --plan docs/superpowers/plans/2026-12-26-c4-1-schema-resource-parity.md` and then `select C4.1 --expect-current none`, applying each separately. Change the plan status to `in_progress` while the child is planned, then preview and apply `transition C4.1 in_progress --expect planned`.
- [x] For every backlog edit in this plan, run `uv run python .codex/skills/backlog-status/scripts/backlog_status.py` with the indicated arguments. Inspect each dry-run diff and require a clean candidate audit. Repeat the command with `--target-sha256` set to its own original digest and `--apply`. Check the result before preparing the next edit. Keep hooks enabled and follow Git authorization for commits.
- [x] Recheck `git status -sb`, the reviewed plan and `uv run python .codex/skills/backlog-status/scripts/backlog_status.py next`. Require zero findings and execution authorized for C4.1.

## Task 1 — Check the five families together

**Files:** Modify `tools/installed_smoke.py`. Create `tests/test_schema_inventory.py`.

**Interface:** Add `_check_schema_inventory(entries: Iterable[tuple[str, bytes]]) -> None` in the smoke script. It consumes a sequence of resource names and bytes, including repeated entries, and raises `SmokeError` with resource and failed field or missing family. Keep the expected stems independent of file discovery.

- [x] **Red.** Add `test_exact_family_inventory` and `test_rejects_inventory_drift`. Pin these stems in the test from the design table, then enumerate the actual JSON files under `src/xplane_fdau/schemas`.

  | Family | Stem |
  | --- | --- |
  | Measurement catalog | `measurement-catalog` |
  | Source-binding catalog | `source-binding-catalog` |
  | Raw observation | `raw-observation` |
  | Measurement sample | `measurement-sample` |
  | Measurement frame | `measurement-frame` |

- [x] Exercise the five originals in reverse order. In copied entries, remove each family, repeat a pair, reuse a family under another approved name, swap two payloads and add an unknown family. Probe a wrong ID, family URI, dialect, missing properties, broken JSON and versions `true`, `1.0`, `"1"` and `2`. Require specific failure context for each case.
- [x] Add `test_required_family_and_version` with one mutation per subtest for each of the five files. Leave both constants intact. Remove `contract_family` alone from the root `required` array, then remove `schema_version` alone from a fresh copy. Also try a missing or malformed `required` array, a family type of `integer` and version types of `number` and `string`. Require `SmokeError` naming the file and the affected field. Keep the original five payloads as positive controls.
- [x] Run `uv run --locked --all-groups python -m unittest tests.test_schema_inventory -v`. Confirm the new tests fail for the missing inventory check. After implementing identity checks, rerun the focused test to expose the optional-field and type failures before adding those checks.
- [x] **Green.** Define the five stems explicitly. For stem `s`, require filename `{s}-v1.schema.json` and base `https://tvproductions.github.io/xplane-fdau/`. Require exact `$id` under `schemas/`, `$schema` equal to `https://json-schema.org/draft/2020-12/schema`, `properties.contract_family.const` under `contracts/{s}` and `properties.schema_version` with type `integer` and exact integer constant 1. Require the family declaration to have type `string`. Require a root `required` array of strings containing both `contract_family` and `schema_version`. For `properties.schema_version.const`, check `type(value) is int` before comparing the version value. Report the resource and failing JSON path, including the missing field for a membership error. Reject duplicate paths, IDs or families before collapsing entries, and report missing entries after traversal. Convert malformed input to `SmokeError`.
- [x] Repeat the focused test and the five existing schema suites with `uv run --locked --all-groups python -m unittest discover -s tests -t . -p "test_*schema*.py"`. Confirm all pass. Review the focused diff and, when authorized, commit as `test: enforce the five canonical schema identities`.

## Task 2 — Prove byte parity and documentation coverage

**Files:** Extend `tests/test_schema_inventory.py` only. Consume Task 1's independent expected names.

- [x] **Red.** Write `test_schema_mirrors` against a test helper `assert_schema_mirrors(package: Path, docs: Path) -> None` on the test case. Start with the real directories. Use temporary copies to append a single LF to one mirror, remove a mirror, introduce a new file on both sides and swap two documentation copies. Each subtest must name the offending resource. Run the Task 1 focused command and confirm it fails on the missing helper.
- [x] **Green.** Compare the full relative JSON path sets against the five names in each directory. Account separately for the single native FDR mirror `fdr-record-config-v1.schema.json` in `docs/schemas`. Read each pair using `read_bytes()` and compare before parsing. Preserve the per-family tests for canonical encoding, local references and shared definitions.
- [x] Run the schema discovery command again. Require both clean directories to pass and all temporary mutations to be caught. Review and, when authorized, commit as `test: verify canonical schema documentation parity`.

## Task 3 — Verify installed resources and implementation boundaries

**Files:** Modify `tools/installed_smoke.py`, `tests/test_installed_smoke.py` and `tests/test_release_tool.py`. Reuse the existing exact archive verification in `tools/release.py`.

- [x] **Red.** Add `test_installed_schema_inventory` and `test_rejects_unexpected_installed_content`. Check the real package, then use temporary copies to inject an extra JSON file, a nested provider payload, an unimportable standards module, a missing schema and a wrong family in a correctly named file. Preserve existing corrupt-resource tests and the separate native FDR smoke.
- [x] Add `test_inventory_precedes_subpackage_imports`. In a fresh isolated interpreter per case, put only a temporary package copy ahead of the installed package. Create the copy without cached bytecode. Add an unexpected provider module and instrument an existing initializer in that copy to write a marker if executed. Cover `contracts`, `formats.xplane_fdr` and `schemas` separately. Invoke the real `smoke` entry point with the actual checkout path. Require `SmokeError` naming the extra file and an absent marker. Include a positive control that explicitly imports the instrumented package in a separate process and produces the marker. Assert an inventory failure also prevents `import_all_modules` from running.
- [x] Use the release tests' wheel and sdist builders to exercise omission and changed bytes for each of the five canonical paths and extra provider or standards payloads in either archive. Use `wheel_remove`, `wheel_updates`, `tar_remove` and `tar_updates` and require `ReleaseError` at the expected package check. Keep existing duplicate-member checks.
- [x] Run `uv run --locked --all-groups python -m unittest tests.test_installed_smoke tests.test_release_tool -v`. Identify the gap in installed inventory enforcement. Existing archive rejections should already pass.
- [x] **Green.** In `smoke`, import only the root `xplane_fdau` package, check its file location against the checkout, then call `smoke_schema_inventory(package_root: Path) -> None` once with the directory containing that initializer. Move the contracts and native FDR imports below this call. Keep version and legacy checks and the existing `import_all_modules` coverage.
- [x] Enumerate files relative to `package_root` with `Path.rglob`. Compare them against the reviewed paths before any subpackage import, module discovery or package-name resource lookup. Check shipped package files against the reviewed module set from `test_all_installed_runtime_modules_are_discovered_and_imported`, the five schema paths, the existing FDR resource and `py.typed`. Derive module paths correctly for package initializers. Allow only generated bytecode under `__pycache__` as an installation byproduct. Move the reviewed module names into a single tool constant. Test that inventory against the discovered modules and ensure the temporary extra module fails before discovery. Read installed package bytes without consulting checkout resources.
- [x] After the path check passes, read all five approved files directly from `package_root / "schemas"` and pass the filename and bytes for each to Task 1. Wrap I/O errors as `SmokeError` with the resource path. Then resume the existing family smoke checks. Require the clean installed flow to reach module discovery and every injected case to fail at the intended check.
- [x] Repeat the focused smoke and release tests. Run `uv run --locked --all-groups ruff check tools/installed_smoke.py tests/test_schema_inventory.py tests/test_installed_smoke.py tests/test_release_tool.py`, Ruff format with `--check` on those paths and `uv run --locked --all-groups ty check` on the same paths. Review and, when authorized, commit as `test: enforce the installed schema and module inventory`.

## Verification and acceptance evidence

Use `.superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/` as the evidence directory. Follow the C3.5 receipt headers with child `C4.1`, the current date and each receipt’s own subject. Git ignores the directory. Stage only the listed evidence files by exact path with `git add -f -- <path>`. Check each staged diff and ensure its bytes match the worktree before linking it. Use the guarded adapter procedure above for every lifecycle and gate change.

- [x] After the three tasks pass, write `completion.md` (child-level verification, passed) with the focused results. Stage it, set the plan status to `completed` and set Completion evidence to the backtick-quoted repository-relative path. Apply `transition C4.1 implemented --expect in_progress`.
- [x] Require independent review of the full candidate against the design and four gates. Resolve findings test-first. Check that the five names are independent of discovery and all three initializer markers remain absent on rejection. Stage the accepted child-level `review.md` and apply `transition C4.1 reviewed --expect implemented --review .superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/review.md`.
- [x] Run `uv run --offline --frozen --all-groups python .codex/skills/hygiene/scripts/hygiene.py --keep-artifacts` once on the stable candidate. Record HEAD, quality results, strict docs, audit, wheel and sdist hashes, exact contents, byte checks and dependency-free metadata.
- [x] Create an external environment with `uv venv --offline --python 3.12.16 <external-venv>`. Install the retained wheel via `uv pip install --offline --no-deps --python <external-python> <retained-wheel>`. Outside the checkout, run `<external-python> <absolute-path-to-tools/installed_smoke.py> 0.1.0`. From the external interpreter, read each canonical resource with `importlib.resources.files("xplane_fdau.schemas")`. For each of the five filenames in Task 1 assert `resource.read_bytes() == (checkout / "docs" / "schemas" / name).read_bytes()` and record each SHA-256. Keep source paths off the import path.
- [x] While C4.1 is `reviewed`, write `gate-1.md` through `gate-4.md` with kind `verification`, result `passed`, matching gate ordinals, reviewed revision and the corresponding proof in the plan audit below. Record the retained artifact hashes and external results in `verification.json` and link it from the receipts. Explicitly stage those five files by name. For each ordinal `N` from 1 through 4, preview and apply `record-gate C4.1 N --expect-open --evidence .superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/gate-N.md` separately, substituting the number in both places. Confirm 4/4.
- [x] Before verification, commit the reviewed plan, review, completion, four gate receipts, manifest and reviewed backlog changes under the authorized local workflow. Check `git diff --exit-code HEAD -- <paths>` and `git ls-tree -r --name-only HEAD -- <paths>` for those exact files. Require every receipt and the completed plan to match across HEAD, index and worktree. Resolve any mismatch before previewing `transition C4.1 verified --expect reviewed`.
- [ ] Apply the verified transition after a clean preview. Reconcile the release record for C4.1 and the remaining C4.2 through C4.4 work. Record the authorized closeout commit. Run `uv run python .codex/skills/backlog-status/scripts/backlog_status.py audit` and `next`. Require zero findings, C4.1 verified at 4/4 and a clean reviewed tip before offering integration.

## Plan audit

[Design](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md) and [backlog at the planning base](https://github.com/tvproductions/xplane-fdau/blob/206259c76375fceab6f06b469d000d8d5ac874f5/BACKLOG.md#L364) govern the comparisons.

| Design lines | Backlog lines and intent | Assessment |
| --- | --- | --- |
| 175–193 | 366, exact family and version identities | Aligned |
| 1495–1514 | 367, matching package and documentation bytes | Aligned |
| 1953–1958 | 368, complete and unique inventory | Aligned |
| 1749–1755 | 369, installed implementation boundary | Aligned |

| Gate | Planned proof | Assessment |
| --- | --- | --- |
| 1 | Task 1, five mappings, swapped resources, required fields and strict types | Aligned |
| 2 | Task 2, raw bytes and extra or missing mirrors, plus external installed hashes | Aligned |
| 3 | Task 1, duplicate sequence entries and unknown or missing families | Aligned |
| 4 | Task 3, file checks before subpackage imports, initializer sentinels, archive mutations and installed smoke | Aligned |

### Review corrections

| Finding | Planned regression or control |
| --- | --- |
| Schema metadata can look valid while a field is optional | Task 1 removes each field from `required` separately and checks both declared types across all five families. |
| Subpackages can run before the file check | Task 3 checks the installed tree by path and tests three initializers in fresh processes. |
| Ignored receipts can fail the lifecycle audit | Closeout stages each named receipt before linking it and verifies committed bytes before the final transition. |

**Planning verdict:** The revised draft covers all four gates and addresses the three review findings. Jeff approved the corrected plan. The gate receipts and manifest identify the reviewed inputs and verification results.
