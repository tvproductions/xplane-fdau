# Tracked secrets in CI and release readiness implementation plan

- **Governance:** active
- **Status:** completed
- **Date:** 2026-12-30
- **Roadmap child:** `T2.1`
- **Source specification:** `docs/superpowers/specs/2026-12-30-scanner-gates-design.md`
- **Approval:** 2026-12-30 — Jeff approved the review follow-up in chat on December 30.
- **Completion evidence:** `docs/reviews/2026-12-28-tracked-secrets-verification.md`

**Goal.** Preserve decision evidence and reject new findings and invalid
verdicts before artifact creation for the unpublished 0.1.0 candidate.

## Task 1. Preserve the evidence

- [x] Save the four external scripts under `docs/reviews/2026-12-28-c4-4-checks/`
  as text snapshots. Preserve their bytes in `.gitattributes` and compare
  the Git blobs and installed smoke script to the C4.4 receipt.
- [x] Reconcile the redacted review CSV with the decisions at `984647d` by
  path, line and detector, counting duplicates. Describe the limits in
  `docs/reviews/2026-12-28-tracked-secrets-verification.md`.
- [x] Commit the evidence as `docs: preserve C4.4 checks and redacted scanner decisions`.

## Task 2. Enforce the checks

- [x] In `tests/test_release_workflows.py` require the security command in
  both gating jobs before the ordinary check. Reproduce a passing guard on
  a changed verdict using a disposable baseline in `tests.test_quality_secrets`.
- [x] Run `uv run --locked --all-groups python -m unittest tests.test_release_workflows tests.test_quality_secrets -q`
  to demonstrate failure, then add the exact false assertion and the locked
  security step in `.github/workflows/ci.yml` and `.github/workflows/release-readiness.yml`.
  Align `docs/engineering/python.md` with that cadence and rerun the tests.
- [x] Commit as `ci: enforce tracked secrets and reviewed verdicts before artifact builds`.
  Review the branch, then run `uv run --locked --all-groups python tools/quality.py security`
  and `uv run --locked --all-groups python tools/quality.py check`.
  Verify controls in isolation and run the backlog audit and next action.
  Keep local integration subject to the maintainer's choice.
