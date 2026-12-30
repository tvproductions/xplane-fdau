# Windows tracked-file scanner regression verification

- **Child:** `T2.1`
- **Gate:** —
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-28
- **Subject:** Bounded Windows launches, read-only baseline and redacted scanner diagnostics at `3fe03f5`

This result covers the Windows repairs and regression controls only.

The maintenance candidate `3fe03f5` on `fix/tracked-secrets` implements the
approved design in `docs/superpowers/specs/2026-12-28-tracked-secrets-design.md`
under Task 4. The plan in `docs/superpowers/plans/2026-12-28-tracked-secrets.md` covers the scanner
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

## December 30 follow-up on the reviewed baseline

At `596d7a6` the locked scanner reproduced all 1,284 findings by file,
detector and line. The decision log covers 1,245 delivery-record entries,
30 test and tool controls, eight starter lock entries and one Codex pin.
The two keyword findings are constructed error-redaction fixtures. For the
six C3.3 external records at lines 60–63 and 65–66 of the
manifest at `.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/verification.json`,
the maintainer accepted the archived copy and integration receipt as evidence
that the values are log checksums. The original external files were absent.
The archived manifest matched the committed bytes and the integration digest.
The independent main build reproduced both distribution digests.

The pinned hook returns immediately on new findings. Its later cleanup step
can therefore surface stale decisions only after the findings clear.
`ReviewedBaselineTests` now checks every reviewed row directly against its
source, detector and line using the configured scanner. Diagnostics identify
stale coordinates without printing candidate values. Recheck the affected
rows after a pin change, file move or fixture edit. Preserve a decision only
after verifying its source.

The prior 18 decisions remain reproducible with
`git show 596d7a6:.secrets.baseline`. The active baseline retains 14 matching
decisions, including the canonical JSON control at line 77 and the two
documentation controls at lines 287–288. Four retired pins matched
`ea50bf038:.codex/config.toml` line 12 and
`ea50bf038:.skills-first/bundle.lock.json` lines 6, 13 and 29. Their source
values no longer occur in those active files. Scanner settings are identical.

The first corrected scan and audit matched 1,298 decisions. Updating the
starter then moved five reviewed fields to the byte-identical saved lock.
The old marketplace reference is the same starter revision as the saved
lock's line 6. The active config and lock reference the official GZ Lite
0.32.0 commit. The lock also selects gz-skills 0.17.1. Superpowers and the
disabled Backplane retain their pins. The policy digest matches the linked
starter document. The new regression check caught the three outdated
coordinates before reconciliation.

### Decision ledger for the December 30 review

The [redacted ledger](2026-12-30-reviewed-decisions.csv) covers all 1,303
false-positive decisions in 39 files at `984647d`. Compare it with that
revision of `.secrets.baseline` by path (using forward slashes), line and
detector. Count repeated coordinates twice. Two lines each have two findings
with separate reasons. The ledger omits scanner values, digests and source
revision strings. A label of `[revision]` refers to the revision recorded by
the corresponding delivery record or the integration directory suffix.

The 1,284 original reasons include the former Codex reference to the 0.31.1
starter tag at line 30. The saved 0.31.1 lock retains that revision at line 6.
The ledger carries forward the other 1,283 decisions, including the five moved
lock fields, then adds six 0.32.0 decisions and fourteen earlier controls.
The baseline at the reviewed revision supplies the verdict for each row.

The 129 log rows cite local files outside Git. A fresh clone can inspect the
rationale but needs those logs to repeat the byte comparisons. The six
archived-manifest rows record maintainer acceptance of the C3.3 receipt.
The original external logs were missing at review time. The independent
review reported reproducing the build, Twine and inventory digests from
surviving inputs. The artifact record, install and metadata entries at
lines 60, 65 and 66 still depend on the accepted manifest.

The [C4.4 check archive](2026-12-28-c4-4-checks/README.md) preserves the
external procedures cited in the artifact review.
### Workflow regression controls

The [approved follow-up](../superpowers/specs/2026-12-30-scanner-gates-design.md)
adds the locked security step to both artifact prerequisites. The workflow
test failed in both jobs before the change. Afterward the two focused modules
passed all 25 tests. In a disposable baseline, replacing a false verdict with
true, null or numeric zero or deleting the field each produced one failed
subtest. Explicit false passed. The locked hook returned 0 on a clean temporary
Git inventory and 1 after staging a synthetic finding in a Markdown file.

The reviewed security run matched all 1,303 decisions. Comparing the Git
blobs to the C4.4 receipt reproduced all five digests. The ledger matched all
1,301 distinct coordinates with the two repeated coordinates counted twice.
The independent branch review also checked both counts and the stored bytes.
The strict documentation build passed with the external links pinned to the
reviewed revision. The [execution plan](../superpowers/plans/2026-12-30-scanner-gates.md)
records the closeout commands.
