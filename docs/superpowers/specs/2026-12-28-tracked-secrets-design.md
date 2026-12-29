# Windows tracked-file secrets checks

- **Governance:** active
- **Status:** approved
- **Date:** 2026-12-28
- **Decision owner:** Jeff / tvproductions
- **Roadmap epic:** `T2`
- **Roadmap children:** `T2.1`
- **Approval:** 2026-12-28 — Jeff approved the written design with both corrections in chat.

This supplements [Task 4 of the existing onboarding plan](../plans/2026-10-25-strict-heavy-starter-onboarding.md#task-4-implement-explicit-deeper-analysis-with-fail-closed-measurements)
for the unpublished 0.1.0 candidate. C4.4 stays verified.

## Failure and scope

At `f9524c3`, the 778 tracked paths produce a 42,455-unit command line
including the terminating NUL. Windows rejects it with error 206. The
separate audit opens a missing file. Both errors prevent complete evidence.
Restore the checks in `security` and `analysis` under the existing Python
3.12 toolchain. Keep the routine gate, runtime and release scope intact.

## Approaches

Jeff selected bounded invocations of the locked hook. This retains its CLI
and baseline semantics at the cost of extra process starts. Passing paths
on stdin to a new Python wrapper would save those launches but make the
project responsible for the scanner's Python API and comparison behavior.

## Behavior and proof

Share one tracked-file runner between the two commands. Enumerate Git paths
once per scan using NUL delimiters and strict UTF-8. Pass each original path
as a separate argument after `--`. Limit the quoted command including the
prefix, separators and terminator to 24,000 UTF-16 code units, reserving
space for the launcher. Report an oversized single path as incomplete.
Continue all runnable batches after findings and launch failures. Preserve
diagnostics. Analysis returns 2 for incomplete execution, 1 for findings
and 0 for success. Keep the focused command's fail-fast step order and
native failure codes. Run the independent audit in analysis even after errors.

In a separate change, correct the baseline key and four filename fields
to `.gzlite/migrated/.skills-first/bundle.lock.json`. Both Git blobs match.
All four reviewed hashes match the original 0.6.0 file. Only line 21 still
matches the migrated 0.8.0 file. Retain all decisions, hashes and settings.
Review fresh findings individually. Keep the baseline safe from automatic
hook rewrites during verification. Avoid blanket exclusions and regeneration.

### Approved corrections

Read the reviewed baseline once. Start each batch from an independent,
byte-identical temporary copy and discard any edits. Preserve the hook's
baseline self-filter and original tracked path arguments. Verify that the
tracked baseline stays byte-for-byte identical after success, findings,
attempted rewrites, launch failures and cleanup. Run the audit against the
reviewed file. A private copy that changes makes execution incomplete.

Require a valid, nonempty hook findings report for exit 1. An unreadable
input, an ambiguous error, invalid output or an unexpected rewrite takes
precedence over findings. Retain confirmed findings when that happens.
Check readable inputs and scanner diagnostics since the hook can return
success after failing to open a file. Record affected paths and detector
names without exposing candidate secret values.

Use focused unittest for quoting, spaces, Unicode, leading dashes, path
coverage, failure precedence and independent checks. Prove both original
failures on Windows, then rerun the hook, audit and full analysis with fresh
external output. Compare all cognitive findings and retain nonzero results.

## Acceptance criteria

### T2.1 — Project repository-hygiene adapter and fresh artifact verification

This correction covers the tracked-file security checks in the existing
onboarding plan. The Windows scan must account for each Git path across
bounded launches. The audit must resolve the migrated source and protect
candidate values. Verify both commands preserve the reviewed baseline and
report incomplete runs separately from findings. The other acceptance checks
and the existing lifecycle decision stay with their governing records.
