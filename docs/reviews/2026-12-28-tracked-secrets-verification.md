# Windows tracked-file scanner regression verification

- **Child:** `T2.1`
- **Gate:** —
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-28
- **Subject:** Bounded Windows launches, read-only baseline and redacted scanner diagnostics at `3fe03f5`

This result covers the Windows repairs and regression controls only.

The maintenance candidate `3fe03f5` on `fix/tracked-secrets` implements the
[approved design](../specs/2026-12-28-tracked-secrets-design.md) under Task 4. The
[execution plan](../plans/2026-12-28-tracked-secrets.md) covers the scanner
and audit repair. Required release checks remain open for the unpublished
0.1.0 contract kernel. C4.4 stays verified at 5/5.

## Windows controls

- The original 42,455-unit launch failed with error 206. At `3fe03f5` the
  two quoted commands measured 23,955 and 18,952 UTF-16 units. They received
  396 and 386 paths. Concatenating the arguments matched all 782 Git-tracked
  paths in order. Both batches returned 1 with validated findings, zero
  scanner errors or warnings, and identical baseline bytes before and after.
- With the original path the audit raised FileNotFoundError. The migrated
  blob matches the parent of the migration. All four historical labels
  match the original 0.6.0 file. Only line 21 matches the migrated file.
  Reversing five path substitutions restored every original byte. The live
  audit returned 0 with 14 matched reviewed false positives. The baseline
  contains 18 historical decisions. The audit reports occurrences still
  present in the checkout.
- The real locked hook silently skipped a missing input, rewrote a disposable
  line reference and exited 3, and used exit 1 without a report for an
  unstaged baseline. Regression tests cover all three, a valid finding,
  warning-only input failures and cleanup. A batch rewrite never reaches
  the tracked file or a later batch.
- Independent review found disclosure of raw audit values, ambiguous
  scanner diagnostics, malformed filter handling and native path differences.
  Regression controls reproduced each defect before correction. Both entry
  points now capture the raw audit, validate source and category, and retain
  only review coordinates. The locked Windows audit and replay using POSIX
  separators passed. Focused unittest passed 51 tests, with Ruff and ty clean.

## Release findings

The isolated scan and focused security command returned 1. The 1,284
candidates on 35 files comprise 1,282 entropy findings and two keyword
findings. The scan reported 1,245 in tracked delivery evidence, 22 in tests, eight in
tools, eight in starter locks and one in project configuration. Against the
pre-migration inventory, the sole removed candidate was the exact reviewed
line 21. There were zero additions. Keep individual decisions pending.
Local diagnostics retain file, detector and line for each candidate.

Full analysis returned 2. Both scanner invocations completed and the
independent audit ran. Vulture reported its three pre-existing findings
and returned 3, which the existing aggregate maps to 2. The cognitive
inventory had 2,430 functions and zero discovery errors. All 115 violations
matched the prior report by path, name, line and score. The limit stays 15.
Lizard reported 16 functions over 20. Bandit reported 23 issues, including
one new B404 on the subprocess import in `tools/quality_secrets.py`. It uses
the standard quoting helper, completion records and checked Git inventory
errors. Launches use the existing injected runner with separate arguments.
No analyzer exemption or acceptance decision is recorded here.

The routine quality gate is recorded against the final branch tip in the
local task ledger. Full analysis, strict acceptance and publication remain
separate decisions.
