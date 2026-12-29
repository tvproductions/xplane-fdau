# Windows tracked-file secrets checks implementation plan

- **Governance:** active
- **Status:** completed
- **Date:** 2026-12-28
- **Roadmap child:** `T2.1`
- **Source specification:** `docs/superpowers/specs/2026-12-28-tracked-secrets-design.md`
- **Approval:** 2026-12-28 — Jeff approved direct execution with independent branch review in chat.
- **Completion evidence:** `docs/reviews/2026-12-28-tracked-secrets-verification.md`

**Goal.** Complete the tracked-file scan on Windows, preserve the reviewed
baseline and distinguish genuine findings from incomplete analysis.

**Architecture.** Share one Git inventory and bounded hook runner between
the two quality commands. Keep the audit independent. Use the existing locked
Python 3.12.16, uv 0.14.0, detect-secrets 1.5.0 and unittest.

**Design.** [Approved decision and corrections](../specs/2026-12-28-tracked-secrets-design.md).
This is Task 4 follow-up under the [onboarding plan](2026-10-25-strict-heavy-starter-onboarding.md).
Use the chosen Superpowers execution workflow after plan approval.

## Global constraints

Keep C4.4 verified at 5/5 and the pending unpublished 0.1.0 scope intact.
Preserve the routine gate, all thresholds, runtime and lock. Keep hooks active.
Use the isolated branch. Put fresh diagnostics and exit codes outside the
checkout. Keep the original baseline read-only throughout automated checks.
Apply the repository's individual finding review rule. A passing audit alone
cannot close the scan.

## Review focus

- Quoting, supplementary Unicode and the launcher prefix can change batch boundaries.
- A bad path or failed launch can hide a later finding.
- The hook can update a baseline even when it finds nothing new.
- The hook can exit 1 without findings or silently skip a missing path.
- A moved file can carry reviewed entries from a different revision.

### Task 1: Preserve tracked paths across bounded launches

- [x] In `tests/test_quality_secrets.py`, use an injected process runner to
  reproduce the oversized command with a 42,455-unit fixture. Assert ordered,
  exact-once coverage, including spaces, quotes, non-BMP text, newlines and
  leading dashes. Cover the exact cap, a path too large by itself followed
  by valid paths, failed Git, malformed UTF-8 and empty inventory.
- [x] Run `uv run --locked --all-groups python -m unittest tests.test_quality_secrets -v`.
  Observe the original single launch or lost path before making the fix.
- [x] Create `tools/quality_secrets.py`. Use `git ls-files -z --` with the
  configured scope and binary capture. Decode UTF-8 strictly. Reject incomplete
  enumeration. Use `subprocess.list2cmdline` and UTF-16LE byte length divided
  by two plus one for the NUL. Include every fixed argument, the temporary
  filename, `--` and each separator. Pack greedily up to 24,000 units.
- [x] Test that clean, finding, error, clean batches all run. Verify the
  independent report still runs in analysis and the focused gate stops
  between steps. Run both existing quality test modules before wiring.
- [x] Add clean, mixed and all-error controls for both callers in
  `tests/test_quality_tool.py` and `tests/test_quality_analysis.py`.
  Require analysis to run the audit even when the scan fails. Assert the
  focused gate returns the first native error in preference to a finding.
  Use 2 for a launcher error with no native exit status.
- [x] Route only tracked steps in `tools/quality.py:run_steps` and
  `tools/quality_analysis.py:run_analysis` through the shared runner.
  Preserve ordinary step behavior, runner injection and direct script imports.
- [x] Rerun the focused tests. Commit the bounded runner and tests locally
  with the remaining safety cases explicitly open until Task 2.

### Task 2: Isolate hook writes and classify outcomes

- [x] Add real hook fixtures in a disposable Git repository to
  `tests/test_quality_secrets.py`. Exercise a moved reviewed line, a second
  batch with the original line, the baseline itself, a similarly named file,
  an unstaged baseline, a missing file, and a real synthetic finding.
  Record the current mutation, ambiguous 1 and silent 0 before correction.
- [x] Add runner tests for invalid or empty JSON, unrelated paths, stale
  copies, unreadable files, a launch exception followed by valid findings,
  warning-only input failures and cleanup errors. Reject raw secret output.
- [x] Run the focused command from Task 1 and confirm these failures.
- [x] In `tools/quality_secrets.py`, read the reviewed bytes once and
  supply a fresh closed temporary copy per batch. Keep repository cwd,
  relative paths, the unstaged-input check and the original basename filter.
  The locked CLI compares a basename to the entire baseline argument.
  Restore that exact self-filter for temporary paths with an anchored
  basename expression. Check for conflicting existing file filters before
  applying it. Prove other names still scan. Discard private edits and
  detect unexpected differences, including after a zero exit.
- [x] Require readable tracked inputs, and check verbose hook diagnostics
  for read and plugin failures. Capture `--json` as bytes. Accept code 1
  as findings only with a nonempty, valid report for the batch. Print safe
  path, line and detector details. Keep confirmed findings if another
  input fails. Report execution failures ahead of findings. Map incomplete
  analysis to 2, findings to 1, clean to 0. Preserve focused native errors
  such as 3. An ambiguous 1 needs an explicit execution-error diagnostic.
- [x] Include a fresh private baseline comparison in every test. Require a
  control with conflicting filters to fail explicitly. Verify the unchanged
  reviewed file still produces the same audit after a simulated rewrite.
  Never print captured raw output or include it in a failure message.
- [x] Run the real-hook controls and verify original bytes, reviewed hashes,
  per-batch starting bytes and temporary cleanup across every exit path.
  Run the three focused modules and commit the scanner safeguards separately.

### Task 3: Repair the reviewed path and verify the candidate

- [x] Test the live baseline in `tests/test_quality_secrets.py`. Require a
  readable tracked destination and consistent result key and filenames.
  Reproduce the old missing-file failure with the locked audit.
- [x] Compare the migration's parent blob and migrated blob, then verify
  the four original 0.6.0 revision hashes and the surviving line 21 match.
  In `.secrets.baseline` change only the key and four filenames to
  `.gzlite\migrated\.skills-first\bundle.lock.json` using the existing separator style.
  Prove the reverse substitution restores the exact original bytes.
- [x] Run the focused tests and the locked audit again. Stage only the
  reviewed correction and its test for the separate local baseline commit.
- [x] Run a real tracked-file scan in isolation, including when Bandit
  stops the focused command early. Capture the status separately.

```powershell
uv run --locked --all-groups python -c "from tools import quality as q, quality_analysis as a; raise SystemExit(a.run_analysis(q.COMMANDS['security'][1:2]))"
uv run --locked --all-groups detect-secrets audit --report .secrets.baseline
```

- [x] Run both tracked-file entry points on Windows. Confirm Git inventory
  equals the flattened batch paths and the largest command fits the cap.
  Check baseline bytes and record findings separately from execution errors.
  Distinguish a prior Bandit failure in `security` from an actual hook run.
- [x] Run the following checks on the reviewed branch. Save each exit
  status and diagnostics. Use a unique external JSON destination.

```powershell
uv run --locked --all-groups python -m unittest tests.test_quality_secrets tests.test_quality_tool tests.test_quality_analysis -q
uv run --locked --all-groups python tools/quality.py security
uv run --locked --all-groups python tools/quality.py analysis --output "$env:TEMP/fdau-analysis-$([guid]::NewGuid()).json"
uv run --locked --all-groups python .codex/skills/backlog-status/scripts/backlog_status.py audit
uv run --locked --all-groups python .codex/skills/backlog-status/scripts/backlog_status.py next
```

- [x] Compare cognitive path, function, line and score with the retained
  115-row report and explain every delta. Account for hook findings by
  file, detector and location. Keep unresolved reviews open. Require
  individual evidence before any additional baseline decisions.
- [x] Obtain independent review, address findings, then run
  `uv run --locked --all-groups python tools/quality.py check` once on the
  settled revision. Record the exact branch HEAD and remaining acceptance
  failures. Leave integration and publication for their own decisions.
