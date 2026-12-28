# C4.4 Built and installed artifact matrix and independent review

- **Governance:** active
- **Status:** completed
- **Date:** 2026-12-28
- **Roadmap child:** `C4.4`
- **Source specification:** `docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md`
- **Approval:** 2026-12-28 — Owner approved the Windows-first matrix in chat. Direct execution with independent code and artifact review.
- **Completion evidence:** `.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/completion.md`

**Goal.** Give the release reviewer a reproducible answer to one question.
Does the exact unpublished 0.1.0 candidate deliver the approved contract kernel
when built and installed outside this repository?

**Baseline.** The December 28 remote tag and release checks found no published
baseline. The selected scope in `BACKLOG.md`
covers M0, B1.1 and C1.1 through C4.4. Preserve Python 3.12, the standard-library
runtime, v1 wire bytes and native FDR behavior. Defer acquisition, recording,
projection and G1 to their assigned bundles. Keep the 0.1.0 version across project,
runtime, lock, changelog and workflows. A completed matrix supplies evidence for
a later release decision. STRICT acceptance, publication-policy changes, tags,
uploads and GitHub releases have separate authority.

## Entry and file ownership

- [x] The [Linux CI run](https://github.com/tvproductions/xplane-fdau/actions/runs/52352577244)
  passed quality, artifacts and installed-wheel on
  `dbf1385f4c81c37976628c48628ff69ef78b3820`. The default Linux installation passed
  outside the checkout. The guarded handoff cleared C4.3, confirmed
  `write_plan child=C4.4`, then selected C4.4 with all five gates open.
- [x] Obtain explicit plan approval. Record its date, owner and execution method
  in this file. Confirm the dedicated worktree descends from the verified revision.
  Set the plan to approved and link it in the guarded transition to planned.
  Record the plan as in progress before implementation. Commit the reviewed
  plan and ledger changes with `docs: plan C4.4 artifact verification`.
- [x] For each ledger edit run `uv run python .codex/skills/backlog-status/scripts/backlog_status.py`
  followed by the exact operation below. Preview, inspect the diff and require
  a clean post-change audit. Repeat with `--target-sha256` using the original
  digest and `--apply`. Run `audit` and `next` after each change. Stop on drift.
  Use `transition C4.4 planned --expect specified --plan docs/superpowers/plans/2026-12-28-c4-4-artifact-matrix.md`
  then `transition C4.4 in_progress --expect planned`. Confirm the adapter's
  recommendation for active selection if required.

Use the existing validators in `tools/release.py` and `tools/installed_smoke.py`.
Keep one evidence directory, `.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/`.
Store the five receipts, `review.md`, `verification.json` and `completion.md` there.
Keep generated archives and environments outside the worktree.

## Task 1 — Establish what existing checks prove

- [x] Review the five acceptance gates in `BACKLOG.md`
  against the design and the release validator. Inspect the package allowlist,
  schema and corpus mirrors, archive metadata, RECORD hashes, and installed
  origin checks. Trace each of the three builds and five installations back to
  its inputs. Identify any check that can pass by reading the checkout.
- [x] Run the focused controls below. Require both the shared-file regression and
  repeated-input rejection. Confirm malformed resources, changed schema and corpus
  bytes, unsafe members, extra provider files and runtime requirements are detected.

```powershell
uv run --locked --all-groups python -m unittest -v tests.test_conformance_manifest tests.test_conformance_resources tests.test_release_tool tests.test_installed_smoke tests.test_release_workflows
```

- [x] Reuse passing controls. If a named check is missing, first add the smallest
  failing mutation to its owning test in the command above. For archive failures
  mutate the wheel and sdist independently. For installed failures inject a
  shadow package or a bad installed resource. Require the intended diagnostic,
  then correct the owning validator and rerun the affected class. Keep the
  default Linux install and fixture pins. Commit necessary fixes as
  `test: close gaps in contract artifact verification`. Escalate any wire,
  dependency, package-layout or public API change for scope review.

## Task 2 — Review the code and freeze the candidate (gate 4, first pass)

- [x] Have an independent reviewer check the approved design, the C1.1–C4.3
  evidence and all five gates against the code and tests. Inspect package ownership,
  dependency boundaries, the Linux shared-file regression and import isolation.
  Record the base, reviewed HEAD, reviewer, commands and findings in `review.md`.
  Gate 4 stays open until the reviewer has examined the built and installed results.
- [x] Resolve material findings and obtain independent re-review. Record a clean
  `git status --porcelain`, `git rev-parse HEAD`, `git rev-parse 'HEAD^{tree}'`,
  backend pin and lock digest. Repeat affected checks and review if a build,
  runtime, resource, test or validation input changes.

## Task 3 — Build the candidate and compare its contents (gates 1 and 2)

Windows is the primary build and verification host. Build once per route at
the reviewed revision. Transfer the same wheel files to Linux so an installation
difference can be traced to the host or installer. Keep each output directory
separate because all three wheels have the same filename.

| Build | Input | Purpose |
| --- | --- | --- |
| Hygiene pair | Clean checkout, default uv build | Retain this exact wheel and source archive for release review. |
| Direct wheel | Clean checkout, explicit wheel-only build | Check which files the checkout supplies. |
| Rebuilt wheel | Retained source archive in an external directory | Prove a downstream builder can recreate the wheel using the archive alone. |

- [x] Record the Windows version, architecture, `uv --version` (0.14.0) and
  `uv run --locked python -VV` (3.12.16). Run complete hygiene once on the
  reviewed commit. Stop on any nonzero exit. Retain the validated pair.

```powershell
uv run --offline --frozen --all-groups python .codex/skills/hygiene/scripts/hygiene.py --keep-artifacts
```

- [x] For gate 1 retain the lock, audit, strict docs and quality results,
  including Ruff, ty and all unittest counts, skips, warnings and duration.
- [x] For gate 2 set `$pair` to the retained directory. Set `$direct` and
  `$rebuilt` to distinct empty external directories. Use absolute paths.
  Record the original wheel and sdist digests before further work. Build the
  direct wheel from the worktree root.

```powershell
$sdist = Join-Path $pair 'xplane_fdau-0.1.0.tar.gz'
$wheelName = 'xplane_fdau-0.1.0-py3-none-any.whl'
Get-FileHash -Algorithm SHA256 -LiteralPath $sdist,(Join-Path $pair $wheelName)
uv build --offline --no-sources --wheel --out-dir $direct .
if ($LASTEXITCODE) { throw 'Direct build failed' }
```

- [x] In an empty working directory outside every checkout, clear PYTHONPATH
  and PYTHONHOME. Build the third wheel solely from the original sdist.
  Keep the original pair intact.

```powershell
uv build --offline --no-sources --wheel --out-dir $rebuilt $sdist
if ($LASTEXITCODE) { throw 'Source archive rebuild failed' }
Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $direct $wheelName),(Join-Path $rebuilt $wheelName)
```

- [x] From the worktree, validate each comparison wheel with a verified copy
  of the original sdist. Require zero exit from each native command.

```powershell
foreach ($dir in @($direct, $rebuilt)) {
    $copy = Join-Path $dir (Split-Path -Leaf $sdist)
    Copy-Item -LiteralPath $sdist -Destination $copy -ErrorAction Stop
    if ((Get-FileHash $copy).Hash -ne (Get-FileHash $sdist).Hash) { throw 'sdist digest changed' }
    uv run --offline --frozen --all-groups twine check --strict (Join-Path $dir $wheelName)
    if ($LASTEXITCODE) { throw "Metadata check failed in $dir" }
    uv run --offline --frozen --all-groups python tools/release.py check-dist $dir
    if ($LASTEXITCODE) { throw "Archive check failed in $dir" }
}
```

- [x] Check every archive against the source inventory. Compare canonical and
  native schemas, corpus v1 resources and mirrors, modules, type marker, version,
  license, CLI entry point, metadata and wheel RECORD hashes. Require zero runtime
  dependencies and reject provider files, caches and checkout-only content.
- [x] Use Python 3.12 `zipfile` to reject duplicate members before comparing
  names and uncompressed bytes across all three wheels, including metadata and
  RECORD. Record every SHA-256 by build route, even for equal hashes. Explain
  any container-only differences. Block on unexpected payload or digest drift.

## Task 4 — Install the verified files and review the results (gates 3 and 4)

- [x] Run these five required checks. Verify each archive's SHA-256 against
  Task 3 immediately before installation. Use a fresh environment and external
  working directory per cell. A failed or missing result leaves gate 3 open.

| Wheel | Windows, primary host | Linux, default uv linking |
| --- | --- | --- |
| Retained hygiene wheel | Full smoke on the proposed release file | — |
| Direct checkout wheel | Full smoke | Full smoke |
| Wheel rebuilt from retained sdist | Full smoke | Full smoke |

The Windows run exercises the exact wheel retained for release review.
The other four runs compare the same files across hosts. Compare the two
routes on Windows first, then compare each wheel with its Linux result.
Record which step diverged: build, installation, import, resource read or CLI.
The earlier Linux CI run establishes the starting point for C4.4. Each row
above needs evidence from the frozen candidate.

- [x] Use the same uv and Python pins on both systems. Clear PYTHONPATH,
  PYTHONHOME and UV_LINK_MODE in each fresh shell. Set the wheel, environment
  and `tools/installed_smoke.py` paths to absolute paths. Use native Windows
  paths and the environment's own console script. Record actual link behavior.

```powershell
uv venv --offline --python 3.12.16 $envDir
if ($LASTEXITCODE) { throw 'Could not create isolated environment' }
$scripts = Join-Path $envDir 'Scripts'
$python = Join-Path $scripts 'python.exe'
uv pip install --offline --no-deps --python $python $wheel
if ($LASTEXITCODE) { throw 'Wheel installation failed' }
$env:PATH = $scripts + [IO.Path]::PathSeparator + $env:PATH
& $python -I -B $smoke 0.1.0
if ($LASTEXITCODE) { throw 'Installed smoke failed' }
```

- [x] On Linux use a native filesystem with the uv cache and environment on
  the same volume. Record whether the two equal canonical fixtures share an
  inode. Keep the hard-link regression in Task 1 even when an installer copies
  files. Investigate failures under the original link mode.

```bash
set -eu
unset PYTHONPATH PYTHONHOME UV_LINK_MODE
uv venv --offline --python 3.12.16 "$envDir"
uv pip install --offline --no-deps --python "$envDir/bin/python" "$wheel"
export PATH="$envDir/bin:$PATH"
"$envDir/bin/python" -I -B "$smoke" 0.1.0
```

- [x] Capture OS, interpreter, package, manifest and CLI origins, command and
  exit code for every cell. Confirm installed package files match the verified
  wheel apart from installer caches. Require the 64 ordered conformance passes,
  installed schema checks and native CLI round trips. Reject checkout or
  editable imports. Preserve the failed command and output if any check fails.
- [x] For gate 4, have the independent reviewer reconcile the frozen revision,
  all archive hashes, the wheel comparisons and all five installed results.
  Record a separate dated decision in `review.md`. Resolve and re-review
  material findings. Require independent acceptance with no unresolved
  load-bearing finding before closing gate 4. Recheck any evidence affected
  by corrections.

## Task 5 — Bind evidence and close the child (gate 5)

- [x] Record the exact candidate commit and tree, tool versions, OS, commands,
  results and the name, size and SHA-256 of each archive in `verification.json`.
  Label the hygiene wheel and sdist as the release-review pair. Give the direct
  and rebuilt wheels separate entries. Link each install to its build route,
  host and exact tested digest. Include the isolated environment
  origins and installed results. Rehash retained files and reconcile against
  validation output before closing. Identify the reviewed release inputs if
  a later commit only records evidence. Exclude later technical changes.
- [x] Write `gate-1.md` through `gate-5.md` with the child, gate, kind, result,
  date and subject headers used by C4.3. Link the exact proofs. Complete this
  checklist and link `completion.md`. Require accepted independent review in
  `review.md`. Use the guarded adapter for `transition C4.4 implemented --expect in_progress`,
  `transition C4.4 reviewed --expect implemented --review .superpowers/sdd/2026-12-28-c4-4-artifact-matrix/review.md`,
  and `record-gate C4.4 N --expect-open --evidence .superpowers/sdd/2026-12-28-c4-4-artifact-matrix/gate-N.md`
  for N from 1 through 5. Require five valid receipts before
  `transition C4.4 verified --expect reviewed`.
- [x] Reconcile the existing release scope in `BACKLOG.md` and the proved
  milestones in `ROADMAP.md`. Preserve any outstanding STRICT, policy and
  publication decisions. Run the strict audit, next action, `git diff --check`
  and strict documentation build. Commit `docs: record the reviewed 0.1.0 artifact matrix`.
  Present the verified branch for integration. Stop before selecting a successor.

## Plan audit

### Intent to scope

| Design requirement | Backlog | Assessment |
| --- | --- | --- |
| [Candidate checks and review](../specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#c44-builtinstalled-artifact-matrix-and-independent-review) | `BACKLOG.md` lines 399–408 | Aligned. Each design requirement has a matching gate. |
| `ROADMAP.md` lines 315–338 | `BACKLOG.md` lines 108–157 | Aligned. Acquisition and publication follow separate decisions. |

### Scope to plan

| Backlog gate | Task and evidence | Assessment |
| --- | --- | --- |
| 1 | Task 3, full hygiene transcript and test count | Aligned |
| 2 | Tasks 1 and 3, hygiene pair, checkout wheel and external sdist rebuild | Aligned |
| 3 | Task 4, three Windows and two Linux installations | Aligned |
| 4 | Tasks 2 and 4, independent code review and artifact sign-off | Aligned |
| 5 | Task 5, revision and archive digests | Aligned |

All five gates have a verification step. The plan covers the existing 0.1.0
scope. The accepted review and the archive identity checks are linked in the completion record.

## Verified results

The retained pair, checkout wheel and downstream rebuild passed the inventory
checks. The downstream build used the pinned backend in a local wheelhouse.
All three Windows and both Linux environments passed the installed checks.
The independent reviewer accepted the input revision and the five results.

Use the exact revision and archive SHA-256 values in the completion evidence.
The release reviewer owns the separate acceptance and publication decisions.
