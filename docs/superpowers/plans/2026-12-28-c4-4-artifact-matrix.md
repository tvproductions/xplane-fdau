# C4.4 Built and installed artifact matrix and independent review

- **Governance:** active
- **Status:** draft
- **Date:** 2026-12-28
- **Roadmap child:** `C4.4`
- **Source specification:** `docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md`
- **Approval:** —
- **Completion evidence:** —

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
- [ ] Obtain explicit plan approval. Record its date, owner and execution method
  in this file. Confirm the dedicated worktree descends from the verified revision.
  Set the plan to approved and link it in the guarded transition to planned.
  Record the plan as in progress before implementation. Commit the reviewed
  plan and ledger changes with `docs: plan C4.4 artifact verification`.
- [ ] For each ledger edit run `uv run python .codex/skills/backlog-status/scripts/backlog_status.py`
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

- [ ] Review the five acceptance gates in `BACKLOG.md`
  against the design and the release validator. Inspect the package allowlist,
  schema and corpus mirrors, archive metadata, RECORD hashes, and installed
  origin checks. Check source, sdist, direct wheel, rebuilt wheel and both
  installations separately. Identify any check that can pass by reading the checkout.
- [ ] Run the focused controls below. Require both the shared-file regression and
  repeated-input rejection. Confirm malformed resources, changed schema and corpus
  bytes, unsafe members, extra provider files and runtime requirements are detected.

```powershell
uv run --locked --all-groups python -m unittest -v tests.test_conformance_manifest tests.test_conformance_resources tests.test_release_tool tests.test_installed_smoke tests.test_release_workflows
```

- [ ] Reuse passing controls. If a named check is missing, first add the smallest
  failing mutation to its owning test in the command above. For archive failures
  mutate the wheel and sdist independently. For installed failures inject a
  shadow package or a bad installed resource. Require the intended diagnostic,
  then correct the owning validator and rerun the affected class. Keep the
  default Linux install and fixture pins. Commit necessary fixes as
  `test: close gaps in contract artifact verification`. Escalate any wire,
  dependency, package-layout or public API change for scope review.

## Task 2 — Review and freeze the candidate (gate 4)

- [ ] Request independent whole-candidate review against the approved design,
  all five backlog gates and the C1.1–C4.3 evidence. Have the reviewer compare
  actual inventory and dependency boundaries with the contract, inspect the
  Linux regression, and trace each installed test back to an archive. Record
  base, reviewed HEAD, reviewer, commands, findings and disposition in `review.md`.
- [ ] Resolve material findings with failing regression coverage and green
  focused checks. Obtain independent re-review of affected changes. With zero
  open load-bearing findings, record clean `git status --porcelain`, `git rev-parse HEAD`,
  `git rev-parse HEAD^{tree}` and exact input revisions before the full gate.
  Treat a change to a build, runtime, fixture, test or validation input as stale
  evidence. Repeat affected review and proof on the new candidate.

## Task 3 — Validate source and both build paths (gates 1 and 2)

- [ ] Record Windows or Linux host, architecture, `uv --version` (0.14.0),
  `uv run --locked python -VV` (3.12.16), backend pin and lock digest. Use one
  complete hygiene run at the reviewed SHA. Retain the actual validated pair.

```powershell
uv run --offline --frozen --all-groups python .codex/skills/hygiene/scripts/hygiene.py --keep-artifacts
```

- [ ] Gate 1 requires exit zero from the lock, audit, strict docs and quality
  checks including Ruff, ty and the entire unittest suite. Record counts, skips,
  warnings, duration and commands. Preserve any failure and investigate it.
- [ ] Set `$pair` to the retained directory. Validate exactly one
  `xplane_fdau-0.1.0-py3-none-any.whl` and `xplane_fdau-0.1.0.tar.gz`.
  Check exact paths and bytes for the five canonical schemas, native FDR schema,
  corpus v1 manifest and fixtures, modules and type marker. Compare mirrored
  resources, metadata, version, license, CLI entry point and RECORD. Require
  empty runtime dependencies and exclude provider, cache and checkout content.
- [ ] In a new external directory with the project and user Python paths cleared,
  build only from the retained sdist with the pinned backend. Use a fresh
  `$rebuilt` directory and absolute paths. Keep the original pair intact. For the external commands set
  `$pair` and `$rebuilt` to distinct absolute directories and pre-create the empty rebuild directory.

```powershell
$sdist = Join-Path $pair 'xplane_fdau-0.1.0.tar.gz'
$wheelName = 'xplane_fdau-0.1.0-py3-none-any.whl'
uv build --offline --no-sources --wheel --out-dir $rebuilt $sdist
Get-FileHash -Algorithm SHA256 -LiteralPath $sdist,(Join-Path $pair $wheelName),(Join-Path $rebuilt $wheelName)
```

- [ ] Compare both wheel inventories and uncompressed bytes using Python 3.12
  `zipfile`. Require identical files, metadata and RECORD. Inspect duplicates
  before comparing names. Record each archive digest independently. If archive
  hashes differ, explain the precise container differences and block any
  unexplained drift. Use `Copy-Item -LiteralPath $sdist -Destination $rebuilt` and verify the
  copy against the original sdist digest. Run the following from the worktree. Never overwrite the
  original archives.

```powershell
uv run --offline --frozen --all-groups twine check --strict "$rebuilt/$wheelName"
uv run --offline --frozen --all-groups python tools/release.py check-dist $rebuilt
```

## Task 4 — Exercise each installed wheel (gate 3)

- [ ] Repeat the following sequence for the direct wheel and the sdist-built
  wheel in separate new environments outside every checkout. Set `$wheel` to
  the absolute verified archive, `$envDir` to a fresh external path, `$smoke`
  to the absolute path of `tools/installed_smoke.py`, and run in a fresh shell
  from the external directory. Clear PYTHONPATH and PYTHONHOME. Require default
  uv linking on Linux. Record the actual link behavior. Use the same supported
  patch on the Windows host. Capture the interpreter and CLI origins.

```powershell
uv venv --offline --python 3.12.16 $envDir
$scripts = Join-Path $envDir 'Scripts'
$python = Join-Path $scripts 'python.exe'
uv pip install --offline --no-deps --python $python $wheel
$env:PATH = $scripts + [IO.Path]::PathSeparator + $env:PATH
& $python -I -B $smoke 0.1.0
```

- [ ] On Linux use `bin/python` and `PATH="$envDir/bin:$PATH"`, call the
  absolute installed interpreter with `-I -B`, and run the same smoke script.
  Require zero exit, installed module and manifest origins under the environment,
  64 ordered passing conformance results, installed schema bytes and CLI
  round trips. Compare the installed package inventory against its own wheel
  excluding installer-generated caches. Fail if an editable install or checkout
  satisfies the imports. Record proof for each wheel separately.
- [ ] Give the reviewer the archive hashes and installed results. Reopen gate 4
  review for unresolved differences. Preserve the exact tested files for the
  separate release decision.

## Task 5 — Bind evidence and close the child (gate 5)

- [ ] Record the exact candidate commit and tree, tool versions, OS, commands,
  results, wheel and sdist names, sizes and SHA-256 values in `verification.json`.
  Identify the rebuilt wheel separately. Include the isolated environment
  origins and installed results. Rehash retained files and reconcile against
  validation output before closing. Identify the reviewed release inputs if
  a later commit only records evidence. Exclude later technical changes.
- [ ] Write `gate-1.md` through `gate-5.md` with the child, gate, kind, result,
  date and subject headers used by C4.3. Link the exact proofs. Complete this
  checklist and link `completion.md`. Require accepted independent review in
  `review.md`. Use the guarded adapter for `transition C4.4 implemented --expect in_progress`,
  `transition C4.4 reviewed --expect implemented --review .superpowers/sdd/2026-12-28-c4-4-artifact-matrix/review.md`,
  and `record-gate C4.4 N --expect-open --evidence .superpowers/sdd/2026-12-28-c4-4-artifact-matrix/gate-N.md`
  for N from 1 through 5. Require five valid receipts before
  `transition C4.4 verified --expect reviewed`.
- [ ] Reconcile the existing release scope in `BACKLOG.md` and the proved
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
| 2 | Tasks 1 and 3, inventory and sdist rebuild | Aligned |
| 3 | Task 4, isolated smoke for each wheel | Aligned |
| 4 | Tasks 2 and 4, independent review and resolution | Aligned |
| 5 | Task 5, revision and archive digests | Aligned |

All five gates have a verification step. The plan covers the existing 0.1.0
scope. Independent review of the actual candidate and its artifacts is pending.
