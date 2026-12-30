# Tracked secrets in CI and release readiness

- **Governance:** active
- **Status:** implemented
- **Date:** 2026-12-30
- **Decision owner:** Jeff
- **Roadmap epic:** `T2`
- **Roadmap children:** `T2.1`
- **Approval:** 2026-12-30 — Jeff approved both workflow checks, strict verdicts and the evidence archive in chat on December 30.

## Decision

Run the existing locked security command in the CI quality job and the manual
release validation job after dependency sync. Its exit status gates downstream
artifacts. The existing four-check command also runs locally. Putting security
in the workflows gives it independent failure diagnostics and keeps the local
command useful during development.

Require each reviewed decision to be exactly JSON false. Source coordinates
alone cannot distinguish a reviewed false positive from a confirmed or
unreviewed finding. The tracked scan also covers files outside the baseline.
CI observes pushes after they reach GitHub. Publication requires separate
approval.

## Acceptance criteria

### T2.1 — Project repository-hygiene adapter and fresh artifact verification

Reject synthetic findings, stale or deleted decisions, and missing, null or
positive verdicts. Keep scanner diagnostics redacted. Retain a ledger keyed
to the reviewed revision with paths, lines, detectors and reasons. Identify
local evidence and missing originals. Preserve the four external C4.4 scripts
byte for byte against the receipt. The existing smoke script supplies the
fifth input. The unpublished 0.1.0 contract kernel remains verified through
C4.4 with release acceptance pending.
