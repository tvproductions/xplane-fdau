# Project Handoff

## Step 7 integrated, analysis work continues — 2026-12-31

Resume [Task 4, Step 7](docs/superpowers/plans/2026-10-25-strict-heavy-starter-onboarding.md#L126).
This entry supersedes the December 30 resume instructions. The previous
checkpoint and both subsequent refreshes passed CI. After reading the session
authorities, verify this handoff's push and its quality, artifacts and
installed-wheel jobs.

```powershell
git fetch origin
git status --short --branch
git rev-list --left-right --count HEAD...origin/main
$checkpoint = git log -1 --first-parent --format=%H --grep="^docs: hand off Step 7 remediation and verified worktree cleanup$" -- HANDOFF.md
if (!$checkpoint) { throw "Missing Step 7 handoff" }
git diff --name-only "$checkpoint^" $checkpoint
gh run list --workflow ci --commit $checkpoint
```

Expect only this file in the handoff commit. Check any newer commits before
relying on the evidence. The pre-integration receipt at 00:23 UTC on January 1,
2027 records a passing offline hygiene run for `026a449` on Windows Python
3.12.16 with 1,114 unittest tests, strict docs, lint, formatting, type checks
and validation of both the wheel and source distribution.
Archive preflight and an external installed-wheel smoke check passed on the
same artifacts. Clean main fast-forwarded from `d6920b8` to the exact tested
commit. The backlog audit found zero issues and returned `wait` at C4.4
(verified 5/5). The [contract kernel](BACKLOG.md#selected-first-release-scope-and-version-decision--2026-11-22)
remains the initial unpublished 0.1.0. STRICT acceptance and publication
approval are open. Acquisition, recording, replay and projection belong to later bundles.

Only the main checkout remains. Both remote feature tips were already ancestors.
The merged Step 7 branch was deleted. The local October dependency branch
at `f81c4c2` retains six unique commits for the
[superseded tooling design](docs/superpowers/specs/2026-10-11-skills-first-native-adoption-design.md#L19).
Local recovery files under `.superpowers/worktree-archive/` include
`dependency-refresh-f81c4c2/october.bundle`, October review records and
`analysis-step7-026a449/` with reports and the pre-integration receipt.
Keep raw scanner findings and candidate values private.

### Next correction

The [December 31 analysis](docs/reviews/2026-10-25-strict-heavy-starter-adoption.md#L718)
covered 193 files with zero discovery errors and 42 passing local controls.
The analysis exited 1. Cognitive findings fell from 115 to 92 across 46 files,
including 17 cleared in the backlog adapter. The next finding is
[`_members`](src/xplane_fdau/acquisition/_frame_validation.py#L94) at 32
against 15. Confirm the failing score on matching inputs, then preserve
document order, first error and path with focused controls before simplifying
the function. Keep the current thresholds. Reuse matching evidence.

Lizard still flags 16 functions and two modules. Bandit has 22 low and one
medium finding to assess. Vulture is clear. The isolated hashed dependency
audit passed for 134 packages with zero skips or known advisories. The earlier
timeout cause remains unknown. Cohesion review and GZ Lite review of the
Python 3.12 template adaptation remain open. Retain Wily pending a decision.
Keep the two definition traversals separate pending design review. The
December 30 entry records the ordering and error-path cases and the outstanding
`load_record_config` path and storage rationale.

## Scanner review complete, resume release acceptance — 2026-12-30

**Resume at [Task 4, Step 7](docs/superpowers/plans/2026-10-25-strict-heavy-starter-onboarding.md#L126).**
First verify the checkpoint on GitHub. Then produce a fresh analysis report on
the clean checkout and compare it with the December 30 findings below. The
maintainer returned the independent review of `596d7a6..984647d`, approved
both security steps, strict verdicts and evidence retention, then selected
local integration. The independent review is complete.

### Verify the save point

At 19:06 UTC on December 30, local `main` was clean at `0ae97a0`, four commits
ahead of fetched `origin/main` at `f2d1995`. This entry precedes the authorized
ordinary sync. Read [AGENTS.md](AGENTS.md) and its session authorities, then
identify the exact handoff commit and inspect its push run.

```powershell
git fetch origin
git status --short --branch
git rev-list --left-right --count HEAD...origin/main
$checkpoint = git log -1 --first-parent --format=%H --grep="^docs: hand off verified scanner gates and open release acceptance$" -- HANDOFF.md
if (!$checkpoint) { throw "Missing scanner gate handoff" }
git diff --name-only "$checkpoint^" $checkpoint
gh run list --workflow ci --commit $checkpoint
```

Expect only `HANDOFF.md` in the checkpoint diff. At sync closeout expect zero
divergence and passing quality, artifacts and installed-wheel jobs on that
commit. Check any later commits or failed jobs before relying on the result.
The workflow runs after pushes to main and on pull requests. Both CI and
manual release readiness now run the locked security command before the
routine gate and artifact creation. Direct pushes reach GitHub before CI.
Repository settings at review time allowed direct pushes and had secret
scanning and push protection disabled.

### Verified candidate and evidence

Local main fast-forwarded to the reviewed tip. The temporary scanner branch
and worktree were removed. The October dependency-refresh worktree is separate.
On Windows Python 3.12.16 the reviewed revision passed the full routine gate
with 1,111 unittest tests, strict docs, Bandit, tracked scan and the audit of
1,303 decisions. All 25 scanner and workflow tests passed again on main.
The baseline stayed byte-identical. Each finding needs an explicit false
verdict. [Verification and evidence limits](docs/reviews/2026-12-28-tracked-secrets-verification.md)
cover the regression controls, the [redacted ledger](docs/reviews/2026-12-30-reviewed-decisions.csv)
and the [C4.4 checks](docs/reviews/2026-12-28-c4-4-checks/README.md).
The snapshots and tracked smoke script match all five receipt digests.
The 129 log rows rely on local files outside Git. Three original C3.3 inputs still
depend on the accepted manifest. Keep raw findings and candidate values out
of reports. Follow the [approved plan](docs/superpowers/plans/2026-12-30-scanner-gates.md)
for the exact workflow commands.

### Resume the open acceptance work

The [backlog audit and next action](.codex/skills/backlog-status/SKILL.md)
reported zero findings and `wait` at C4.4, verified 5/5. The remaining work
is cross-cutting acceptance for the unpublished
[0.1.0 contract kernel](BACKLOG.md#selected-first-release-scope-and-version-decision--2026-11-22).
The release review still needs applicable STRICT evidence and a separate
publication decision. The current audit enforces the release prohibition.
Keep the existing thresholds and scope. Obtain approval for behavior changes,
tool retirement, additional gates, hosting controls or publication.

Run the [analysis command](docs/engineering/python.md#adoption-and-release-acceptance)
with a new output path outside Git. Record its exit status and check discovery
before comparing findings.

~~~powershell
$report = Join-Path $env:TEMP "fdau-analysis-$([guid]::NewGuid()).json"
uv run --locked --all-groups python tools/quality.py analysis --output $report
$LASTEXITCODE
~~~

The December 30 analysis exited 2. It reported three Vulture findings,
23 Bandit reports, 16 Lizard scores above 20 and 115 cognitive findings
in 57 files with zero discovery errors. These counts overlap. For each required
correction, document the file, function, governing requirement and a failing
control first. A complete run should account for every analyzer and identify
the first remaining reproducible finding. Keep Step 7 open until required
findings pass. Recheck the timed-out vulnerability audit independently.
The reported cache cause and the proposed Wily removal remain unverified.

Keep the [binding](src/xplane_fdau/bindings/_definition_io.py#L53) and
[measurement](src/xplane_fdau/measurements/_definition_io.py#L109) traversals
separate pending a reviewed design.
Using the measurement traversal for bindings
changed parameter order. The reverse substitution preserved the first
authority error. In a measurement with both
freshness fields null and stale first, it moved the first error from
`/freshness/fresh_for_ns` to `/freshness/stale_after_ns`. Preserve these
cases if revisiting shared traversal. The runtime settings rationale also
needs to explain the caller-supplied `load_record_config` path and storage
directory. These follow-ups need their own scope decisions.

## Historical checkpoints

Earlier instructions describe their original revisions. The December 30
checkpoint above supersedes the request for an independent report.

## Await the independent review of the scanner and GZ Lite update — 2026-12-30

**Resume with the independent review of `596d7a6..984647d`.** The maintainer
plans to bring back a Gemini or Claude report. Check the return message and
attachments first. If the report is missing, ask for its text or path and
wait. If present, identify the revision, reproduce the highest-risk claims
first, then report confirmed, disputed and unverified findings with evidence.
Ask for decisions on scope and priority before editing code or changing
gates. At this checkpoint the independent second opinion is outstanding.

### Recover the exact review diff

The original prompt referred to staged changes. The ten reviewed files
are now in [984647d](https://github.com/tvproductions/xplane-fdau/commit/984647d648a134b28608129394e47eaef67c2e57).
This handoff follows in a separate commit. Check the diff from the checkout
root even if the index is clean.

```powershell
git fetch origin
git status --short --branch
git rev-list --left-right --count HEAD...origin/main
$checkpoint = git log -1 --first-parent --format=%H --grep="^docs: resume with the independent scanner and toolchain review$" -- HANDOFF.md
if (!$checkpoint) { throw "Missing review checkpoint" }
$candidate = git rev-parse "$checkpoint^"
if ($candidate -ne (git rev-parse 984647d)) { throw "Review revision changed" }
git log -2 --format="%h %s" $checkpoint
git rev-parse --short=12 "$candidate^{tree}"
git diff --stat 596d7a6 $candidate
git diff 596d7a6 $candidate -- . ':(exclude).secrets.baseline'
git diff --name-only $candidate $checkpoint
gh run list --workflow ci --commit $checkpoint
```

At 17:05 UTC on December 30, local `main` and fetched `origin/main` agreed at
`596d7a6`. Commit `984647d` passed both Ruff hooks and its tree matches the
validated candidate `bcd956dd6a65`. Expect only
`HANDOFF.md` in the second commit. Verify the remote tip and all three jobs
(quality, artifacts and installed-wheel) on the checkpoint. Inspect the
baseline separately with a local JSON comparison of the two revisions.
Include all ten files in the review. If the reviewer used another revision, map
each finding to the matching bytes before applying it. Investigate drift
or failures first. Keep the October dependency-refresh worktree separate.

Read [AGENTS.md](AGENTS.md) and the linked session authorities. Run
[backlog audit and next](.codex/skills/backlog-status/SKILL.md). They passed
with zero findings and `action=wait child=C4.4` (verified 5/5). Keep
[Task 4, Step 7](docs/superpowers/plans/2026-10-25-strict-heavy-starter-onboarding.md#L126)
open for cross-cutting acceptance. The first `0.1.0` remains unpublished.

### If the reviewer needs the brief

Give the reviewer the candidate range above and the following request before
sharing the earlier analysis. Keep the review read-only. Do not send repository
contents to a model or service on the maintainer's behalf.

> Decide whether you would accept this change and whether the scanner and
> starter update belong together. Try to falsify the reviewed secret decisions,
> especially the delivery records and C3.3 receipts. Trace a stale review and
> a new finding in a previously clean file through the hook, ordinary CI and
> release checks. Check the native plugin revisions, project scope, disabled
> components, rollback and runtime settings declaration. Compare the locked uv,
> Ruff and ty checks with the older tools using the same inputs. Identify a
> defect a proposed replacement would miss and a tool we could safely retire.
> Challenge sharing the two `_plain` traversals with a concrete failing case.
> Give a verdict, prioritize findings by impact and cite file, line, reproduction,
> smallest correction and missing evidence. Distinguish observed failures from
> hypotheses. Keep thresholds intact. Leave the checkout and plugin state alone.
> Use unittest. Do not print raw scanner reports, candidate values or hashes.

### Evidence for triage after the independent read

- The [scanner follow-up](docs/reviews/2026-12-28-tracked-secrets-verification.md#december-30-follow-up-on-the-reviewed-baseline)
  covers the old inventory and provenance. The matching archived C3.3
  manifest and integration receipt were accepted to classify six checksums.
  Their original external logs are missing. Keep this limit on the evidence.
  The final [security command](tools/quality.py#L77) and redacted audit
  passed with 1,303 matches in 39 files, including 1,245 in 20 delivery
  records. Scanner settings and path coverage were preserved.
- The [new unittest](tests/test_quality_secrets.py#L334) checks source drift
  in previously reviewed files. Replaying it at the old tip exposed four
  retired pins and three relocated fixtures. A new finding in a previously
  clean file is outside that test. Trace [CI](.github/workflows/ci.yml)
  through [the routine command](tools/quality.py#L109) before proposing
  changes to required checks. The existing CI workflow and hooks did not change.
- [Starter selection](docs/agents/skills-first.md) moved to GZ Lite 0.32.0
  with gz-skills 0.17.1. The active lock and project marketplace agree.
  Superpowers stays at 7.1.0 and Backplane at 0.4.0 stays disabled.
  Fresh Codex discovery at root and under `tools` passed. The external
  control showed no project activation. User defaults matched the earlier
  checksum. The settings check passed on a
  clean export of the reviewed tree. The root run refused the other
  worktree's junction. Leave that worktree alone. The command-reference
  inventory and manpages remain open in the starter guidance.
- Windows Python 3.12.16 offline hygiene passed on the ten-file tree,
  including strict docs, Ruff, ty, 1,110 unittest tests, wheel and sdist
  checks. The retained wheel passed isolated installation and CLI smoke.
  Deep analysis exited **2**. Vulture exited 3 for
  [the generator fixture](tests/test_measurement_definition.py#L517)
  and [the stream override](tests/test_measurement_frame_io.py#L46).
  Bandit reported 23 items in tooling and project scripts. Lizard had
  16 scores above 20. Cognitive scoring found 115 violations in 57 files
  across 2,431 functions with zero discovery errors. The violation list
  matched the preceding candidate exactly. These counts overlap.
- The local Astral comparison used uv 0.14.0, Ruff 0.17.8 and ty 1.5.0.
  On the Bandit scope, Ruff `S` matched 9 of 23 reports at the same
  file, line and rule, or 21 with preview. Ruff C901 found none above
  20. Ruff ARG and ty missed the three Vulture coordinates. Compare
  [refresh-time uv audit](tools/dependency_refresh.py#L78) with
  [the pip-audit gate](tools/quality_analysis.py#L334) before deciding
  whether their coverage is interchangeable. The [current engineering
  policy](docs/engineering/python.md#adoption-and-release-acceptance)
  governs until a replacement is demonstrated and approved.
- Local-only redacted evidence is in
  `.superpowers/worktree-archive/secret-review-596d7a6/`. See
  `reviewed-596d7a6.csv`, `retired-pin-decisions.json`,
  `starter-0.32.0-coordinates.json` and `validation-0.32.0/closeout.json`.
  The last file binds the candidate and records the hygiene, installed
  smoke and analysis reports. A clone lacks these files. Mark any gap
  explicitly and use the committed receipts and fresh redacted checks.

**Decision still open.** Review the [binding traversal](src/xplane_fdau/bindings/_definition_io.py#L53)
and [measurement traversal](src/xplane_fdau/measurements/_definition_io.py#L109)
for shared versus separate handling. Preserve canonical bytes, number tokens,
binding parameter order, cycle detection, deep inputs and error precedence.
A review recommendation is input to the design. Obtain design and plan
approval before implementation. Keep the release gates open, preserve the
backlog selection and obtain separate authority for publication.

The previous entries below describe their original checkpoints.

## Windows secrets checks repaired on main — 2026-12-28

**Resume [Task 4](docs/superpowers/plans/2026-10-25-strict-heavy-starter-onboarding.md#L126), Step 7 on `main`.** Both Windows execution errors
are fixed. The [scanner verification](docs/reviews/2026-12-28-tracked-secrets-verification.md)
records the path comparison, read-only batches and remaining findings.
First confirm the two keyword hits against the constructed values in the
[catalog fixture](tests/test_source_binding_catalog_io.py#L434) and
[definition fixture](tests/test_source_binding_definition_io.py#L172).
Expect two synthetic inputs. Check the entropy findings individually against
their sources. Record a reason per path, detector and line. Stop if the
evidence for a decision is missing. Preserve prior hashes and settings.

### First checks

Read [AGENTS.md](AGENTS.md) and the linked authorities. Fetch origin and
compare the tips. Use `git log -1 --format=%H -- HANDOFF.md` to identify this
checkpoint and `gh run list --workflow ci --commit <SHA>` to verify quality,
artifacts and installed-wheel on that revision. Investigate drift or failures
before starting another change.

```powershell
uv run python .codex/skills/backlog-status/scripts/backlog_status.py audit
uv run python .codex/skills/backlog-status/scripts/backlog_status.py next
```

Expect zero findings and `action=wait child=C4.4`. C4.4 stays verified at
5/5. This is cross-cutting acceptance work for the initial unpublished
`0.1.0` contract kernel. Leave the separate dependency-refresh worktree
with its owner.

### What passed and what remains

At 00:48 UTC on December 29, clean local `main` at `eab278a` was eight
commits ahead of fetched `origin/main` at `f9524c3`, with zero remote-only
commits. All three CI jobs passed for [that earlier tip](https://github.com/tvproductions/xplane-fdau/actions/runs/52406419950).
The maintainer approved the [design](docs/superpowers/specs/2026-12-28-tracked-secrets-design.md),
direct execution with independent review, and local fast-forward integration.
The exact reviewed tree passed Ruff lint and format, ty and 1,109 unittest
tests on Windows Python 3.12.16. The backlog audit and next action passed
on clean main. The temporary branch and worktree were retired. This requested
handoff and ordinary sync follow that reviewed revision.

At `eab278a` the hook received all 783 tracked paths in Git order in
two launches of 396 and 387 files. Both exited 1 with validated findings,
zero scanner errors and byte-identical baseline contents. The audit matched
14 reviewed false positives and exited 0. The security gate exited 1.
The hook flagged **1,284 candidates in 35 files**, including 1,245 in
20 delivery records. Only the reviewed migrated entry at line 21 dropped
out relative to the pre-correction scan. Review each remaining candidate.
Do not suppress folders, regenerate the baseline or print raw audit output.

**Local evidence on this host** lives in `.superpowers/worktree-archive/tracked-secrets-eab278a/`.
Read `local-integration.json` and `verification-eab278a.json`, then
`review-queue-eab278a.json` for the redacted coordinates and context.
Resolve the receipt's evidence filenames under the archived `evidence/`
directory. The queue includes two synthetic test inputs and 722 locations
whose lines contain a digest matching tracked bytes. Context is a review
aid. Individual dispositions remain open. Elsewhere reproduce the scan
on the same tree with disposable baseline copies.

### Continue release analysis

Use the [Python acceptance rules](docs/engineering/python.md#adoption-and-release-acceptance). Capture a fresh report outside
the checkout, diagnostics and each process exit status. Run the independent
audit through the quality command so logs omit candidate values and lines.

```powershell
uv run --locked --all-groups python tools/quality.py analysis --output "$env:TEMP/fdau-analysis-$([guid]::NewGuid()).json"
```

Analysis exited 2. Vulture returned 3 for three existing findings, which
[the aggregate](tools/quality_analysis.py#L274) maps to 2. Inspect the
[unreachable statement](tests/test_measurement_definition.py#L517) and
[unused arguments](tests/test_measurement_frame_io.py#L46). Lizard still has
16 scores above 20. Bandit has 23 reports, including a new B404 at
[the subprocess import](tools/quality_secrets.py#L8). Keep these checks open.

The qualified scorer measured 2,430 functions with zero discovery errors.
All **115 violations in 57 files** match the earlier run by path, function,
line and score. Keep the limit at 15. Start runtime work with `_plain` in
[bindings](src/xplane_fdau/bindings/_definition_io.py#L53) (54) and
[measurements](src/xplane_fdau/measurements/_definition_io.py#L109) (49).
Prove canonical bytes, tokens, ordering, cycles, depth and error precedence.
Follow design and plan approval, isolated worktree, test-first unittest and
independent review. Compare every reviewed batch across all four scopes.
The earlier handoff below retains the original failing controls and evidence.

Keep the [release gates](ROADMAP.md#version-010-release-gates) open for
strict assessment, a publication record policy and separate authorization.
Refresh affected evidence on the exact candidate. Further integration, child
selection, tags, uploads and publication require separate decisions.

## Finish the 0.1.0 acceptance fixes — 2026-12-28

**Resume on `main` with the open remediation in [Task 4](docs/superpowers/plans/2026-10-25-strict-heavy-starter-onboarding.md#L128).**
Jeff wants the findings fixed and the corrections verified. The shared scorer
is installed. Task 4 stays open until the required findings are resolved.
Use the [Python acceptance rules](docs/engineering/python.md#adoption-and-release-acceptance).
The [scorer integration plan](docs/superpowers/plans/2026-12-28-gz-mindload.md)
covers measurement only. Routine hygiene and green CI can coexist with failed
release analysis.

**First check.** Read [AGENTS.md](AGENTS.md), fetch origin and compare the tips.
Identify the handoff with `git log -1 --format=%H -- HANDOFF.md`. Verify quality,
artifacts and installed-wheel with `gh run list --workflow ci --commit <SHA>`.
Run the backlog audit and next action. Expect zero findings and
`action=wait child=C4.4`. Investigate drift or failures first. C4.4 stays
selected at 5/5. Continue the open release-acceptance work without advancing
the child. Leave the separate dependency-refresh worktree to its owner.

**Start with the two broken secrets checks.** Reproduce on Windows with the
[analysis command](tools/quality.py#L161) below. Preserve both exit status and
diagnostics. Use a fresh output path outside the checkout for each run.

```powershell
uv run --locked --all-groups python tools/quality.py analysis --output "$env:TEMP/fdau-analysis-$([guid]::NewGuid()).json"
```

1. [Tracked-file scan](tools/quality_analysis.py#L267) hit WinError 206 before the scanner started.
   Cover long Windows command lines, paths with spaces, complete tracked-file
   coverage and failure propagation with focused unittest. Bound each invocation
   and prove every tracked path is checked even after a finding.
2. The report step in [the security commands](tools/quality.py#L68) reads
   a stale `.skills-first/bundle.lock.json` reference in `.secrets.baseline`.
   Verify the moved file under `.gzlite/migrated/` and compare the individual
   entries with their source before correcting paths. Preserve reviewed
   findings. Avoid blanket exclusions or baseline regeneration. Rerun both
   checks and the full analysis. Distinguish actual findings from execution
   errors and retain evidence for each.

**Resolve every violation.** At `a7b4e82`, locked gz-mindload 0.2.0 on Python
3.12.16 scored 2,381 functions in 191 files with zero measurement errors.
**115 functions across 57 files exceeded 15** (48 runtime, 25 tools,
22 tests and 20 project adapters). The overall analysis exited 2.
The local evidence is in `.superpowers/worktree-archive/gz-mindload-a7b4e82/`:
`mindload-analysis-a7b4e82.json`, `mindload-output-a7b4e82.txt` and
`mindload-hygiene-a7b4e82.log`. On another host reproduce the baseline
at that revision. Compare `cognitive.violations` by path, function, line
and score. Preserve failures, keep the ceiling at 15 and check for new
violations as well as resolved ones.

Start the runtime work with the two `_plain` projections in
[bindings](src/xplane_fdau/bindings/_definition_io.py#L53) (54) and
[measurements](src/xplane_fdau/measurements/_definition_io.py#L109) (49).
Prove canonical bytes, token handling, ordering, cycle handling, depth and
error precedence before and after each change. Follow the project design,
approval, isolated worktree and independent review steps. Use focused
`unittest` and repeat the measurement after each reviewed batch. Continue
through all four scopes and investigate the other required analysis findings,
including Lizard's 16 scores above 20 and Bandit's 22 findings. Continue until
the checks pass or a concrete blocker or required owner decision intervenes.
In that case identify the exact unresolved function or check.

**Evidence and decisions.** At 23:12 UTC, clean local `main` at `a7b4e82`
was one commit ahead of fetched `origin/main` at `79721a5`. All three jobs
passed for `79721a5`. Jeff chose the local fast-forward and requested this
handoff and ordinary sync. The integrated revision passed offline hygiene with 1,088
tests and archive checks. All 42 local controls passed with the Python 3.12
template-string expectation. GZ Lite review of that adaptation is pending.

STRICT requires a complete passing assessment on the exact candidate.
Rerun the applicable gate and refresh affected build and installed evidence
when inputs change. Keep [the release gates](ROADMAP.md#version-010-release-gates)
open until their own proof exists. Publication policy changes, selection of
another child, local integration of future branches, tags, uploads and releases
retain their separate decisions. The previous C4.4 checkpoint follows for
candidate provenance and historical context.

## C4.4 verified on main — 0.1.0 release review pending — 2026-12-28

**Resume on `main`.** Keep C4.4 selected at [5/5 gates](BACKLOG.md#c44-builtinstalled-artifact-matrix-and-independent-review).
Follow [AGENTS.md](AGENTS.md), including the bounded freshness check, then run
the [backlog audit and next action](.codex/skills/backlog-status/SKILL.md).
Expect zero findings and `action=wait child=C4.4`. Stop on drift or findings.

**First check.** Fetch `origin` and compare `main` with `origin/main`. Identify
the checkpoint with `git log -1 --format=%H -- HANDOFF.md`. Check the push
workflow for that exact revision with `gh run list --commit <SHA> --workflow ci`.
Expect green quality, artifacts and installed-wheel jobs. Inspect any failure
before proceeding. Confirm the archive hashes before reusing the retained files.

**CI follow-up at 19:30 UTC.** The [first handoff run](https://github.com/tvproductions/xplane-fdau/actions/runs/52368467589)
for `ac5d6b5` failed one documentation assertion. The release summary had
dropped the sentence identifying C4.4 as the release readiness milestone.
This checkpoint restores it in [BACKLOG.md](BACKLOG.md#canonical-release-boundary).
Use the first check above to confirm the new run.

**Checkpoint at 19:24 UTC.** Before the first handoff push, clean local `main` was at
`876b137`, four commits ahead of `origin/main` with zero upstream-only commits.
Jeff approved the Windows-first matrix and direct execution with independent
review, then selected local fast-forward integration. The temporary C4.4
branch and worktree were removed after verification. The separate dependency
refresh worktree remains in place.

**What passed.** The [completed plan](docs/superpowers/plans/2026-12-28-c4-4-artifact-matrix.md)
and [five receipts](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/completion.md)
cover the unpublished `0.1.0` candidate at `d23593e`. Offline hygiene passed
1,075 tests on CPython 3.12.16. The direct checkout build and the external
rebuild from the retained source archive matched the retained wheel byte for byte.
The [installation matrix](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/gate-3.md)
passed three Windows and two Linux checks, each with 64 ordered conformance results.
The [independent review](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/review.md)
accepted the code and installed results. The closeout changed only records and
documentation. The [candidate receipt](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/gate-5.md)
and [verification record](.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/verification.json)
identify the tested commit, tree and SHA-256 values. Archives and installation
environments are local to the verification hosts.

**Linux failure resolved.** The [input-path fix](docs/superpowers/specs/2026-12-28-conformance-input-paths-design.md)
enforces unique manifest paths. Linux installers can hard-link equal fixture
bytes under two names. Both Linux installs exercised this case with default uv
linking. The prior C4.3 diagnostic checkpoint below is historical.

**Next decision.** Jeff requested this handoff and ordinary Git sync. Review
the three open [first-release gates](ROADMAP.md#version-010-release-gates)
and the [release authorization policy](BACKLOG.md#canonical-release-boundary)
with him. STRICT acceptance on the exact candidate, a reviewed way to record
authorized publication, and a separate release decision remain pending.
Obtain direction before changing policy or selecting another child. Tags,
package uploads and GitHub releases require separate approval.

## C4.3 on main — Linux installed-wheel check failed — 2026-12-28

**Resume on `main`.** Follow [AGENTS.md](AGENTS.md) and the [managed instructions](AGENTS-gzlite.MD).
Run the bounded freshness check, then [backlog audit and next](.codex/skills/backlog-status/SKILL.md).
Expect zero findings, `action=wait child=C4.3` and [four verified gates](BACKLOG.md#c43-public-api-and-contract-documentation-closure).
Keep C4.3 selected. Investigate the wheel failure before moving to C4.4.

**First check.** Fetch `origin` and compare the tips. Use `git log -1 -- HANDOFF.md`
to identify this checkpoint and inspect `ci` for that exact SHA. If the failure
recurs, download the run's `distribution` artifact and reproduce the
[installed-wheel job](.github/workflows/ci.yml) with Python 3.12.16 on Linux
outside the checkout. Verify that imports and the v1 manifest come from the wheel.

**Observed at 13:22 UTC.** Before this handoff, clean `main` and `origin/main` both
pointed to `5addcf18e97c6d42d83a6e45e3ad59fd3ad9d3bc`. The
[CI run for that commit](https://github.com/tvproductions/xplane-fdau/actions/runs/52303005451)
passed `quality` and `artifacts`. The `installed-wheel` job installed the wheel,
then exited 1 with `installed v1 conformance results differ from expected inventory`.
The log omitted the failing case IDs. The [local wheel checks](.superpowers/sdd/2026-12-27-c4-3-public-api-closure/verification.json)
passed on Windows. The cause is open.

**Diagnostic step.** Inspect the status and report returned by
`run_manifest` in [the smoke check](tools/installed_smoke.py#L318).
For status 2, call [the manifest reader](src/xplane_fdau/conformance/_manifest.py)
to capture the corpus error. For status 1, compare the failed case IDs and
reported paths or digests with the manifest. For status 0, compare the ordered
result rows with the expected inventory. The [runner](src/xplane_fdau/conformance/_runner.py)
defines these outcomes. Preserve the failing evidence and the existing checks.

**Decision point.** Jeff requested this handoff and Git sync. Both backlog
checks returned zero findings. C4.3 remains verified in the ledger. Clear the
CI failure and obtain Jeff's approval before selecting C4.4. The preceding
checkpoint links the design, review and five remaining release gates.

## C4.3 verified and integrated on main — 2026-12-28

**Resume on `main`.** Follow [AGENTS.md](AGENTS.md) and the [managed instructions](AGENTS-gzlite.MD).
Run the bounded freshness check, then [backlog audit and next](.codex/skills/backlog-status/SKILL.md).
Expect zero findings, `action=wait child=C4.3` and [four verified gates](BACKLOG.md#c43-public-api-and-contract-documentation-closure).
Stop on drift or findings. Keep C4.3 selected until Jeff authorizes C4.4.

**Local checkpoint before sync.** Jeff approved the plan and chose local
integration. Clean `main` fast-forwarded from `5377230` to
`3973f09b4d6a5f0ba049befc085cbd19f36076e1`. The temporary C4.3 branch and worktree
were removed after verification. The October dependency worktree remains separate.
The pre-handoff fetch showed 27 local commits and zero upstream-only commits
relative to `origin/main` at `42d6e77`.

**Delivered.** [C4.2](.superpowers/sdd/2026-12-27-c4-2-conformance-corpus/completion.md)
covers 64 wire cases and 16 contextual checks.
[C4.3](.superpowers/sdd/2026-12-27-c4-3-public-api-closure/completion.md)
adds four public operations and executable examples. The [approved API amendment](docs/superpowers/specs/2026-12-27-c4-3-public-api-closure-design.md)
and [ADR-0001](docs/architecture/ADR-0001-002-canonical-operations.md)
place the helpers above the four model packages. The [review](.superpowers/sdd/2026-12-27-c4-3-public-api-closure/review.md)
records the definition byte comparison fix, fresh imports and existing private
validation and serialization helpers shared across bindings and measurements.

**Verification.** The [completed plan](docs/superpowers/plans/2026-12-27-c4-3-public-api-closure.md)
and [offline verification](.superpowers/sdd/2026-12-27-c4-3-public-api-closure/verification.json)
cover 1,074 passing tests on Python 3.12.16, both archive hashes and installed smoke
at `4994287bc2698bb0cd7ba2e867b604b549933d0a`. Five fresh import orders matched the source.
Eight additional wheel tests used external fixtures and schema test dependencies.
Only delivery records changed after that run. Integrated inputs matched and both
backlog checks passed. The retained archives and isolated environment are local
to the verification host.

**Sync and next decision.** Jeff requested a fresh handoff and ordinary Git sync.
Identify this checkpoint with `git log -1 -- HANDOFF.md`, fetch `origin`, compare the
tips and check `ci` for the pushed SHA. Once Jeff authorizes C4.4, preview
`select none --expect-current C4.3`. Inspect the diff and audit, then apply with
the original SHA-256 and `--apply`. Expect `action=write_plan child=C4.4`.
Use the [approved design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#c44-builtinstalled-artifact-matrix-and-independent-review)
and [all five gates](BACKLOG.md#c44-builtinstalled-artifact-matrix-and-independent-review). Obtain plan approval
before implementation. C4.4 owns the artifact matrix and independent review
for the unpublished `0.1.0` candidate. Publication needs separate approval.

## C4.1 verified and integrated on main — 2026-12-27

**Resume on `main`.** Read [AGENTS.md](AGENTS.md) and the [managed instructions](AGENTS-gzlite.MD).
Run the read-only freshness check and the [backlog audit and next action](.codex/skills/backlog-status/SKILL.md).
Expect zero findings, `action=wait child=C4.1` and [four verified gates](BACKLOG.md#c41--schema-resource-parity-and-version-inventory).
Stop on drift or an audit finding. Keep C4.1 selected until Jeff authorizes C4.2.

**Checkpoint at 14:41 UTC.** Jeff selected local integration. Clean `main`
fast-forwarded from `206259c` to `f04d792290892bdeaa75521945c675d7faefc875`.
The C3.5 and C4.1 feature worktrees and local branches were removed after
verification. The October dependency worktree remains separate. A fresh fetch
put `origin/main` at `914845a`, 16 commits behind local `main` with zero unique
upstream commits. The outgoing range covers [C3.5](.superpowers/sdd/2026-12-26-c3-5-frame-closure-validation/completion.md)
and [C4.1](.superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/completion.md).

**Installed proof.** The [approved plan](docs/superpowers/plans/2026-12-26-c4-1-schema-resource-parity.md)
and [independent review](.superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/review.md)
cover the five exact schema IDs, family mappings, mandatory fields, integer
versions and rejection of unexpected files before subpackage imports.
[Offline hygiene](.superpowers/sdd/2026-12-26-c4-1-schema-resource-parity/verification.json)
passed 1,027 tests on `dbf1de0`. All five installed schemas matched the
source and documentation copies byte for byte. Subsequent commits changed
delivery records only. On integrated `main`, the technical inputs and both
archive hashes matched, isolated Python 3.12.16 wheel smoke passed again,
and both backlog checks returned zero findings. Retained builds and temporary
environments are local to the verification host.

**Sync and next decision.** Jeff requested this handoff and ordinary Git sync.
Identify the checkpoint with `git log -1 -- HANDOFF.md`, fetch `origin` and compare
the tips. Check `ci` for that exact pushed SHA. Once Jeff authorizes the
[C4.2 conformance corpus](BACKLOG.md#c42--accepted-rejected-and-canonical-conformance-corpus),
preview `select none --expect-current C4.1` with the backlog adapter. Inspect
the diff and audit, then apply with the original SHA-256 and `--apply`. Expect
`action=write_plan child=C4.2`. Use the [approved design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#c42--accepted-rejected-and-canonical-conformance-corpus)
and all four C4.2 gates. Obtain plan approval before implementation. The
unpublished first release remains `0.1.0` with C4.2 through C4.4 remaining.
Publication requires separate authorization.

## C3.5 verified, awaiting integration — 2026-12-26

**Resume on `feature/c3-5-frame-closure-validation`.** Read [AGENTS.md](AGENTS.md)
and [the managed instructions](AGENTS-gzlite.MD), run the freshness check,
then run the [backlog audit and next action](.codex/skills/backlog-status/SKILL.md).
Expect zero findings and `action=wait child=C3.5` with [four verified gates](BACKLOG.md#c35--frame-closure-canonical-ordering-and-validation).
Stop on drift or an audit finding. The next decision is local integration.

**Checkpoint at 16:03 UTC.** The clean feature worktree started this
save point at `65377de80c111f4eb8ae9eb4c183e3de859fa48e`, eight commits
ahead of freshly fetched `origin/main` at `914845a`. Local `main` was clean at
that base. Jeff approved the [revised plan](docs/superpowers/plans/2026-12-26-c3-5-frame-closure-validation.md)
and requested this handoff and ordinary Git sync. Find the handoff revision
with `git log -1 -- HANDOFF.md`. Fetch and compare the feature tip with its
upstream before continuing. The October dependency worktree is separate.

**Delivered.** [C3.5](.superpowers/sdd/2026-12-26-c3-5-frame-closure-validation/completion.md) adds
`acquisition.validate_frame`. It checks scope, exact evidence and parent pins,
canonical sample order and timing across clock domains. An earlier sample's
stale reference takes precedence over later member errors. Observation arrival
order is preserved, including unused evidence.

**Verification.** [Independent review](.superpowers/sdd/2026-12-26-c3-5-frame-closure-validation/review.md) was accepted.
[Offline hygiene and installed proof](.superpowers/sdd/2026-12-26-c3-5-frame-closure-validation/verification.json)
cover candidate `6fb63a3`. All 1,022 tests passed, and the retained wheel passed
external Python 3.12.16 smoke. Subsequent changes through `65377de` cover evidence,
the plan and release accounting. The retained builds and temporary environments
are local. Recheck applicable CI on the exact pushed SHA.

**After Jeff selects integration**, verify clean worktrees and the reviewed
revision, follow the [exact fast-forward procedure](AGENTS.md#exact-local-fast-forward-verification)
and confirm `main` matches the verified tip before cleanup. Keep C3.5 selected
until Jeff authorizes the next child. Then preview `select none --expect-current C3.5`,
review its diff and audit, and apply the guarded digest. Expect
`action=write_plan child=C4.1`. Use the [C4.1 gates](BACKLOG.md#c41--schema-resource-parity-and-version-inventory)
and obtain plan approval. The first release remains unpublished at `0.1.0`
with C4.1 through C4.4 remaining.

## GZ Lite migration and dependency refresh — 2026-12-26

**Resume on `main`.** Read [AGENTS.md](AGENTS.md) and [the managed
instructions](AGENTS-gzlite.MD) in a fresh Codex session. Run the session-entry
freshness check and the [backlog audit and next action](.codex/skills/backlog-status/SKILL.md).
The audit passed and `next` returned `action=wait child=C3.4` with all four
gates verified. Stop there until Jeff authorizes C3.5. Then preview
`select none --expect-current C3.4`, inspect the diff and audit, and apply
the reviewed digest. Expect `action=write_plan child=C3.5`. Use the
[C3.5 gates](BACKLOG.md#c35--frame-closure-canonical-ordering-and-validation)
and obtain plan approval before implementation.

**Save point.** At 13:41 UTC, local `main` and freshly fetched `origin/main`
were both at `655942e`. Jeff requested a fresh handoff and ordinary sync of
the migration and dependency refresh in this checkout. Find the resulting
commit with `git log -1 -- HANDOFF.md` and recheck upstream on resume. The
separate October dependency worktree is outside this save point. The first
release remains unpublished `0.1.0`, gated through C4.4.

**GZ Lite.** The guarded 0.8.0 → 0.31.1 migration verified Codex discovery
at the project root and under `tools`. The [active lock](.gzlite/bundle.lock.json)
selects Superpowers 7.1.0 and gz-skills 0.17.0. Backplane stays disabled.
The previous lock is preserved under `.gzlite/migrated/.skills-first/`.
Windows `status` reported configured with no pending files. The `freshen`
preview reported current with zero writes or deletes. Use `gzlite:gzl-update`
for future starter updates. Historical plans describe the earlier installation.

**Tooling.** Python stays at 3.12.16. uv and uv_build are pinned to 0.14.0.
Both workflows use setup-uv 10.4.2. The refresh updated 46 locked packages,
including filelock and docutils. [Python policy](docs/engineering/python.md)
records the four remaining transitive constraints. The guarded refresh
reported zero blockers and zero advisory findings across 133 registry packages.
The default PyPI pip-audit timed out twice. A separate batched pip-audit
against OSV checked all 128 applicable Windows pins with zero findings or skips.

**Verification.** The project refresh adapter passed focused tests, offline
hygiene (strict docs, backlog, Ruff, ty, unittest, wheel and sdist validation),
and the isolated Python 3.12.16 matrix. The source run passed 1,007 tests and
the installed wheel passed its smoke check. All 33 reviewed paths matched the
passing candidate before this handoff edit. Temporary builds were local only.
Check hosted CI against the pushed SHA before relying on hosted results.

## Local QC cadence simplified — 2026-12-13

**Resume point.** Start on `main` and run the session-entry backlog audit and
next action. Expect no findings and `action=wait child=C3.4`. C3.4 is verified
at 4/4. When Jeff authorizes C3.5, preview `select none --expect-current C3.4`
and apply the reviewed backlog digest. Expect `action=write_plan child=C3.5`.
Use the [C3.5 gates](BACKLOG.md#c35--frame-closure-canonical-ordering-and-validation)
for the plan and obtain approval before implementation.

**QC decision.** Jeff requested a simpler cadence after C3.4 ran the full
suite on three implementation commits and again in hygiene. Commits now run
staged Python Ruff lint and format checks. Run focused tests during edits and
one complete gate before integration. Offline hygiene calls that gate once
and validates one artifact pair. Use `--keep-artifacts` if installed smoke
needs that wheel. An exact local fast-forward reuses the recorded gate and
artifact evidence. Follow the [current policy](docs/engineering/python.md#local-verification-cadence)
when planning C3.5. The earlier entries record historical verification.

**Verification.** The QC changes passed one offline hygiene run on Windows
Python 3.12.16 with 1,007 unittests, strict docs and backlog checks, and a
validated wheel and sdist. The real hook skipped a docs-only input and ran
both Ruff checks for a Python input. The artifact pair is local-only under
`%TEMP%/xplane-fdau-hygiene-6jacq8h_`. The shell default uv is `0.13.15`.
Verification used the cached executable for the repository pin `0.13.6` via a
process-local PATH adjustment.

**Save point.** At 01:08 UTC on December 14, pre-commit `main` and freshly
fetched `origin/main` both pointed to `7d353f7`. Jeff authorized this handoff
and ordinary Git sync. The first release remains unpublished `0.1.0` and
five children remain through `C4.4`. The dependency-refresh worktree remains
at `f81c4c2`.

## C3.4 integrated into main — 2026-12-13

**Resume point.** Start on `main`, read the session-entry authorities, and run
the strict backlog `audit` and `next`. Expect no findings and
`action=wait child=C3.4`. C3.4 is selected and verified at 4/4. When Jeff
authorizes C3.5, preview `select none --expect-current C3.4`, inspect the
backlog diff and audit, and apply it with the printed target digest. Expect
`action=write_plan child=C3.5`. Draft the single-child plan for frame closure
and obtain approval before implementing it. Stop if the audit reports a finding
or the governing authority has changed.
[Frame closure design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#measurement-frame)
[C3.5 gates](BACKLOG.md#c35--frame-closure-canonical-ordering-and-validation)

**Verified delivery.** Jeff chose local integration. `main` fast-forwarded to
the exact verified commit `ec97398cfa63e914ff20b192e6c4e9159c72faa3`.
C3.4 delivers immutable version-1 frames, binary interchange, and a mirrored
schema. It enforces canonical sample order and frame-local observation UUID
membership while preserving observation arrival order. C3.5 owns unique
member identities, exact reference and derivation closure, and cross-record
timing and session checks. Independent review found two diagnostic-order
issues. Both were corrected and verified test-first. Windows Python 3.12.16
offline hygiene passed 1,007 unittests. All 11 focused main checks passed,
including external installed-wheel smoke. Both rebuilt artifacts matched
the verified branch by SHA-256. The temporary worktree and branch were removed.
[C3.4 completion](.superpowers/sdd/2026-12-13-c3-4-measurement-frame/completion.md)
[Verification manifest and frame timings](.superpowers/sdd/2026-12-13-c3-4-measurement-frame/verification.json)

**Local evidence.** The main verification receipt, cleanup log, archived
branch evidence and two preserved planning edits are under
`.superpowers/sdd/c3-4-integration-2026-12-13-ec97398/` in this checkout.
`main-verification.json` identifies the retained external wheel, sdist and
smoke environment. The dependency-refresh worktree remains at `f81c4c2`.

**Release and open work.** The first release is still unpublished `0.1.0`.
Five selected children remain from C3.5 through C4.4. The selected scope,
version agreement and release acceptance gates are in BACKLOG. The December 13
maintenance findings below remain open. Keep the current backlog subdivision
pending the shared gzlite and gzkit work-unit review. Jeff raised the cost of
repeated full suites during C3.4. The implementation plan used three technical
commits, each running the full hook. Review commit boundaries when planning
C3.5. The repository's hook and hygiene requirements govern verification.
[Release scope](BACKLOG.md#selected-first-release-scope-and-version-decision--2026-11-22)

**Save point.** At 21:41 UTC, before this handoff commit, clean local `main`
was at `ec97398`, five commits ahead of freshly fetched `origin/main` at
`1dbe19a`, with zero commits behind. Jeff authorized this handoff and ordinary
Git sync. Recheck HEAD and upstream on return.

## C3.3 integrated into main — 2026-12-13

**Resume point.** Start on `main`, read the session-entry authorities, and
run the strict backlog `audit` and `next`. Expect no findings and
`action=wait child=C3.3`. C3.3 remains selected and verified at 4/4. When
Jeff authorizes the next child, preview `select none --expect-current C3.3`
with the backlog adapter, inspect its diff and audit, then apply the printed
target digest. Expect `action=write_plan child=C3.4`. The approved frame design
and backlog gates govern the plan. Obtain plan approval before implementation.
[Frame design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#measurement-frame)
[C3.4 gates](BACKLOG.md#c34--measurement-frame-record-and-schema)

**Verified delivery.** Jeff chose local integration. Main fast-forwarded to
the exact verified branch commit `dcc6339ba47672477a8624c4cee585b3bf2432f8`.
Independent review accepted all corrections. Windows Python 3.12.16 offline
hygiene passed 985 unittest cases. All 11 focused main checks passed, including
strict backlog audit, the live-state tests, artifact metadata and inventory,
and external installed-wheel smoke. Both rebuilt artifact hashes matched the
branch. The temporary feature worktree and local branch were removed after
verification. [C3.3 completion](.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/completion.md)
[Verification manifest](.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/verification.json)

**Local evidence and preserved drafts.** The main verification receipt,
cleanup log, and archived feature evidence are under
`.superpowers/sdd/c3-3-integration-2026-12-13-dcc6339/`. The three earlier
main planning edits are preserved in that archive and in local stash
`397c929624ddf1f9c9f5557b918d40beebcda266`. The main verification receipt
names the retained external wheel, sdist, and environment. The separate
dependency-refresh worktree remains at `f81c4c2`.

**Release and open work.** The first release remains unpublished `0.1.0`.
Six selected children remain from C3.4 through C4.4. The existing release
acceptance gates and separate publication decision govern that bundle. The
December 13 maintenance findings below remain open. Keep the current backlog
subdivision pending the shared gzlite and gzkit work-unit review. The C3.3
completion and archived logs record the full-hook and hygiene timing evidence.
[Release scope](BACKLOG.md#selected-first-release-scope-and-version-decision--2026-11-22)

**Save point.** Observed at 19:13 UTC before this handoff commit. Clean local
`main` was at `dcc6339`, five commits ahead of freshly fetched `origin/main`
at `5a3fd57`, with zero commits behind. Jeff authorized this handoff and
ordinary Git sync. Recheck the resulting HEAD and upstream on return. Earlier
sections record dated history.

## C3.3 verified and awaiting integration decision — 2026-12-13

Resume on `feature/c3-3-sample-lineage` using this worktree. Read the session
authorities and run strict backlog `audit` and `next`. Expect no findings and
`action=wait child=C3.3`. The selected child is verified at 4/4 gates.
The first unresolved decision is how to integrate the branch.

The sample and closure validators, executable guide, and external wheel
check are complete. Independent review accepted the fixes for range flags,
diagnostic ordering and identity, and the traversal and timing test gaps.
Windows Python 3.12.16 offline hygiene passed. The external wheel passed
lineage, installed import, and native FDR checks. The verified technical
commit is `7392923469eb63c0af841a18b5449471bc9a5697`. The completion receipt
and manifest bind the exact review and validation evidence.
[Completion](.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/completion.md)
[Manifest](.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/verification.json)

The December 13 remote read observed `origin/main` at `5a3fd57` and the C3.3
save point at `42a2075`. The primary checkout still has the earlier plan
draft and review edits. Its edits require reconciliation if local integration
is selected. The project's exact fast-forward procedure governs integration
after that decision.

The first release remains unpublished `0.1.0`. Six selected children remain
from C3.4 through C4.4. Work-unit sizing remains a separate discussion with
gzlite and gzkit.


## C3.3 implementation checkpoint — 2026-12-13

**Resume point.** Open `feature/c3-3-sample-lineage` from the local worktree
or its ordinary GitHub save point. Its base is
`5a3fd575ce09d1a8a4e8d89a76f4adbdf07b2657`. Read the normal session
authorities and run the strict backlog audit and next action. Expect no
findings and `action=execute_plan child=C3.3`. C3.3 is selected and
`in_progress` at 0/4 gates. Jeff approved direct execution. Start at
[Task 4](docs/superpowers/plans/2026-12-13-c3-3-sample-lineage-validation.md#task-4--document-the-validation-boundary-and-prove-installed-imports)
with failing tests for the guide and installed behavior. Then complete
independent review, stable offline hygiene, the external Python 3.12.16
wheel proof, and the four gate receipts.

**Saved work.** The approved
[C3.3 plan](docs/superpowers/plans/2026-12-13-c3-3-sample-lineage-validation.md)
and [canonical design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#measurement-sample)
capture the review decisions. Runtime Tasks 1–3 implement selected catalog
and normalized value validation, ordered raw lineage and failure policy, and
the public sample and closure validators. All three showed the expected
missing-implementation failure and passed their focused suites (21, 55, and
51 tests respectively) with Ruff and ty. The first full commit hook ran
963 tests and found one failure in the installed-module inventory due to
the new catalog helper. The checkpoint updates the exact inventory for
all four new modules. Task 4 guide and installed lineage smoke, independent
review, and delivery verification remain pending. An ordinary checkpoint
commit requires the project's normal hooks.

**Workflow constraint.** Keep C3.3 and the current backlog authority intact.
Jeff asked to investigate a common strategy for smaller tracked units with
gzlite, including implications for gzkit and other GovZero projects, before
changing subdivision. Continue using the existing lifecycle until that
strategy is agreed. Capture this run's evidence for that discussion. The
Tasks 1–3 checkpoint groups their runtime additions with the exact inventory
change. Each focused test cycle stays separate. The first full hook took
409.821 seconds and the inventory failure required a rerun.

**Git and local evidence.** Observed at 17:01 UTC before the checkpoint
commit. The managed worktree is
`C:/Users/Jeff/.codex/worktrees/e90f/xplane-fdau`. A fresh remote query
showed `origin/main` at the baseline above and no existing C3.3 branch.
Jeff authorized a handoff and ordinary Git sync of this work. Recheck the
feature branch HEAD and its upstream on resume. The primary checkout
contains the earlier plan-review edits and should be reconciled before any
separately approved integration. The progress ledger and test briefs under
`.superpowers/sdd/2026-12-13-c3-3-sample-lineage-validation/` are local-only.
The primary checkout's ignored `.worktrees/c33-stage/` also holds draft
Task 4 test additions. Use the approved plan to reproduce these if absent.

**Release scope.** Baseline unpublished → pending `0.1.0`, with metadata,
runtime, lockfile, and changelog in agreement. C1.1 through C3.2 are verified.
C3.3 through C4.4 remain in the first release, with later bundles and
release acceptance governed by [BACKLOG.md](BACKLOG.md). The checkpoint is
an implementation save point. Integration and publication require their
respective decisions.


## C3.2 synced and maintenance findings recorded — 2026-12-13

**Observed at 14:42 UTC.** A fresh fetch confirmed that clean local `main`
and `origin/main` matched at `236ec678f752bab22aa0efa63ea613ffb067a929`
before this handoff commit. Earlier entries are dated history. Jeff authorized
this checkpoint and ordinary Git sync. Recheck the revision on return.

**Resume point.** Read the session-entry authorities in `AGENTS.md` and run
the strict backlog `audit` and `next`. Expect no findings and
`action=wait child=C3.2`. C3.2 is verified with all four gates and remains
selected. When Jeff authorizes the next child, preview
`select none --expect-current C3.2` via the backlog adapter, then apply the
reviewed digest. Expect `action=write_plan child=C3.3`. The
[approved canonical design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#c33--rawsample-lineage-and-cross-contract-validation)
and [C3.3 gates](BACKLOG.md#c33--rawsample-lineage-and-cross-contract-validation)
govern the plan. Obtain plan approval before implementation. Stop on any audit
finding or changed authority.

**Verified delivery.** C3.2 delivers version-1 measurement samples, binary
interchange, and a mirrored schema. The [completion record](.superpowers/sdd/2026-11-22-c3-2-sample/completion.md)
and [verification manifest](.superpowers/sdd/2026-11-22-c3-2-sample/verification.json)
bind the reviewed code, installed-wheel proof, and gate evidence. Linux CI
passed its quality, artifact, and installed-wheel jobs
[at the synced revision](https://github.com/tvproductions/xplane-fdau/actions/runs/49117122475).
The December 13 Windows portability review ran Python 3.12.16 with uv 0.13.6.
Ruff, format, ty, and 957 unittest cases passed. macOS execution is unverified.

**Open maintenance.** The read-only dependency review found 30 advisory
entries for development dependency `filelock` 4.2.6. The candidate 4.5.3 fits
the installed parent bounds and returned an empty OSV result. The full adapter
report is local-only in the Windows temp directory as
`xplane-fdau-dependency-review-2026-12-13-1797169789306.json`. Rerun the adapter
before any approved refresh. Retain Python 3.12.16 and review uv and uv_build
0.13.15 and ty 1.4.0 as candidates. [GZ Lite 0.22.0](https://github.com/tvproductions/gzlite/releases/tag/v0.22.0)
requires a managed migration review. The documented native plugin pin drift
remains open, and Backplane stays deferred.

The portability review reproduced two failures in the
[backlog Git reporter](.codex/skills/backlog-status/scripts/backlog/report.py).
Git configured for Latin-1 log output broke UTF-8 decoding. A valid UTF-8
subject containing `U+2028` broke record parsing through `splitlines()`.
Control commands verified that explicit UTF-8 and NUL delimiters preserve
the subjects. Keep these cases for a focused unittest regression when a fix
is authorized. The static scan also flagged three test-only subprocess calls.

**Release and worktrees.** Current PyPI, GitHub release, and remote tag checks
showed no published baseline. The selected target is the initial `0.1.0`,
with C3.3 through C4.4 remaining under the [release scope](BACKLOG.md#selected-first-release-scope-and-version-decision--2026-11-22).
C4.4 and release acceptance govern publication. Dependency and portability
reviews were read-only. The separate dependency-refresh worktree remains at
`f81c4c2`.

## C3.2 draft ready for review and client deployment decisions recorded — 2026-11-22

**Observed at 23:29 UTC on local `main`** at
`a56489793ad57db35141cec5cb82439f3b6dd68e` before this requested save point.
A fresh fetch showed `main` and `origin/main` aligned. This section is the
resume point. Earlier sections record dated history.

**Resume point.** Read the AGENTS.md session-entry authorities and run strict
backlog `audit` and `next`. Expect no findings, no active child, and
`action=write_plan child=C3.2`. C3.2 is `specified` at 0/4. The
[C3.2 plan draft](docs/superpowers/plans/2026-11-22-c3-2-measurement-sample.md)
already exists. Resume reviewing it in chat with Jeff. Obtain approval of the
complete plan and an execution-method choice before registration, selection
or implementation. Jeff agreed to keep integer nanoseconds for the host age
unit, keep failed normalization absent, preserve stale values with the
appropriate validity and quality, and verify nested observation hashes.
The exact freshness comparison remains C3.3 work.

**Settled client and deployment decisions.** The common FDAU port contract
applies to all eligible clients. Web API and XPPython3 are live integration
profiles. The entire FDAU runtime and deployed XPPython3 plug-in use the
Python 3.12 standard library. A separately deployed Web API adapter may use
Pydantic and translates into FDAU-owned values. Plugin builds use a complete,
byte-identical FDAU package from the version- and SHA-256-pinned PyPI wheel.
Jeff selected `Resources/plugins/PythonPlugins/PI_<name>/`, first to be
qualified on XPPython3 4.8.0. See the [FDAU overview](docs/index.md#xppython3-plugin-deployment),
[scope amendment](docs/architecture/xplane_fdau_core_scope_amendment.md#python-compatibility-policy)
and [deployment handoff](docs/architecture/q4xpcc_phase_24a_contract_handoff.md#future-deployment-proof-undelivered).

**Open proof and future work.** XPPython3 4.8.0 documents the folder layout.
The local simulator last ran 4.7.1 with embedded Python 3.12.2. A standalone
probe with that executable imported acquisition under a private name and
exposed an absolute self-import in the native FDR sink. The packaged build
still needs offline startup, verified import origin, and two differently
pinned plugins in both load orders inside 4.8.0. The
[client contract draft](docs/superpowers/specs/2026-11-22-xplane-fdau-live-client-contract-design.md)
proposes a typed notice for known pre-ingress capture loss. Its wire shape
and outcome rules require review before governing A1.5/A1.7/A1.9. C4.3 work
will close the documented direct and transitive import-check coverage gap.

**Verification and scope.** Earlier in this session, 93 focused tests, strict
MkDocs and backlog audit passed, followed by 29 focused tests and strict
MkDocs on the deployment edits. Recheck the final save point and mandatory
commit hooks. The selected initial release remains unpublished `0.1.0`,
with no remote tags or GitHub releases observed on this fetch. C4.4 and the
existing release acceptance gates govern it. The user authorized this FDAU
handoff and ordinary Git sync. The sibling `gz-starter` checkout has one
local Python engineering policy edit at base `f8e5200` and needs its own
sync request. The FDAU dependency-refresh worktree remains at `f81c4c2`.

## C3.1 integrated and C3.2 planning next — 2026-11-22

**Observed 2026-11-22 20:22 UTC on local main** at
`11613673d9d02e0368e39efc00c91299fab8451e`, before the requested handoff commit
and ordinary Git sync. This section is the current resume point. Earlier
sections are dated history.

**Resume point.** Read the session-entry authorities in AGENTS.md and run the
backlog adapter's strict audit and next action. Expect no findings, an empty
active-child selection, and `action=write_plan child=C3.2`. C3.2, the
measurement-sample record and schema, is `specified` with 0/4 gates. When
planning is authorized, use Superpowers writing-plans and GovZero plan-audit
with the [approved canonical design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md)
and [C3.2 acceptance gates](BACKLOG.md#c32--measurement-sample-record-and-schema).
The first deliverable is one reviewable C3.2 plan. Stop on an audit finding or
changed authority, and obtain plan approval before implementation.

**Completed.** C3.1 is verified with 4/4 gates and integrated at the exact
revision above. Native execution received independent whole-branch review.
All five findings were reproduced and fixed test-first. Branch offline
hygiene, final hooks, and focused main verification passed on Windows with
Python 3.12.16. The fresh wheel and sdist matched the branch hashes and an
isolated wheel install passed public raw-observation and native FDR smoke.
Both the feature branch and worktree were removed after archiving 43 local
execution files. Jeff authorized clearing the completed C3.1 selection. The
guarded adapter changed the selection line and reported C3.2 as next.

**Evidence.** The [completed C3.1 plan](docs/superpowers/plans/2026-11-22-c3-1-raw-observation.md),
[completion](.superpowers/sdd/2026-11-22-c3-1-raw-observation/completion.md),
[review](.superpowers/sdd/2026-11-22-c3-1-raw-observation/review.md), and
[verification manifest](.superpowers/sdd/2026-11-22-c3-1-raw-observation/verification.json)
are committed. Integration logs and artifact identities are local-only under
`.superpowers/sdd/c3-1-integration-2026-11-22-1161367/`. The archived
execution logs remain in `.superpowers/sdd/2026-11-22-c3-1-raw-observation/execution/`.
Use the committed receipts in a fresh checkout. The unrelated dependency
worktree remains at `f81c4c2`.

**Release and save point.** The first selected release is unpublished
`0.1.0`. Eight selected slices remain from C3.2 through C4.4. Use the
[release record](BACKLOG.md#selected-first-release-scope-and-version-decision--2026-11-22)
and [roadmap milestones](ROADMAP.md#planned-release-milestones) for the scope,
version decisions, and acceptance gates. Project policy retains Python 3.12,
uv 0.13.6, unittest, and a standard-library-only runtime. The current
authorization covers the handoff, guarded selection clear, and ordinary Git
sync. C3.2 planning, publication, and Backplane adoption have separate
authority. Recheck Git state after the save-point commit. Save-point logs
are local-only under
`.superpowers/sdd/c3-1-handoff-sync-2026-11-22-1161367/`.

## C2.4 verified and integrated — fresh-session resume, 2026-11-22

**Observed:** 2026-11-22 13:53 UTC, before this requested handoff/save-point
commit and ordinary Git sync. This section supersedes older resume instructions;
retain them as dated history.

**Resume point:** C2.4 is complete, verified with **5/5 gates**, and integrated
into main. Read the normal session-entry authorities, then run strict backlog
`audit` and `next`. Expect no findings and `action=wait child=C2.4`, because the
completed child remains selected. No C2.4 implementation, review, integration or
cleanup step remains. Do not repeat its delivery gates or recreate its removed
feature branch/worktree. Stop on audit findings or authority drift.

When Jeff authorizes continuation, the next dependency-ready product child is
**C3.1, raw-observation record and schema**, currently `specified`, 0/4 gates,
with no implementation plan. First preview
`select none --expect-current C2.4` through the backlog adapter; inspect the
diff/audit, then apply only with its printed target digest. Rerun `next` and
expect `action=write_plan child=C3.1`. Read the approved canonical specification
and C3.1 gates, then use `superpowers:writing-plans` and `gzs-plan-audit` for one
child's plan. This handoff does not clear selection, select C3.1, approve a new
plan or authorize implementation.

**Durable evidence:** The [completed C2.4 plan](docs/superpowers/plans/2026-11-15-c2-4-binding-catalog-validation.md),
[completion](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/completion.md),
[accepted review](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/review.md),
[verification identities](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/verification.json)
and [integration record](.superpowers/sdd/2026-11-15-c2-4-binding-catalog/integration.md)
bind the five acceptance gates and exact source/artifact identities. Jeff chose
native execution and then option 1, local integration. Independent review found
no unresolved issue or deferred minor. The agent's six rulings and their costs
are preserved in completion evidence; algorithm execution remains A1.4, sample
evaluation C3, and shared convenience dispatch C4.3.

Main fast-forwarded exactly to verified branch `f58329b21459aa14c9a16bb178f5ee4847f56a6c`.
Full branch offline hygiene and mandatory hooks passed. All 11 focused main
verification commands passed, including strict fresh wheel/sdist validation and
external Python 3.12.16 installed-wheel smoke; artifact hashes matched the
branch. The integration-record commit is `3f97b62284367a4ee3a182a75276f6a268c3bdcc`.
On November 22 all 144 pinned verification inputs and all 108 preserved execution
files still matched their SHA-256 identities; strict backlog audit/next remained
clean. Historical November 15 gates are not new November 22 artifact executions.

Raw execution evidence and its manifest are **local-only** under
`.superpowers/sdd/2026-11-15-c2-4-binding-catalog/execution/` and its parent.
Integration logs, cleanup proof and the retained artifact pair are local-only
under `.superpowers/sdd/c2-4-integration-2026-11-15-f58329b/`. These paths were
verified here; another checkout must use the committed receipts and reproduce
any newly required proof. Both successful external proof environments and the
temporary b5fd worktree/feature branch were removed after verified preservation.

**Git state:** Main checkout `U:/repos/xp/xplane-fdau` was clean at `3f97b62`.
A fresh fetch found eight commits ahead of `origin/main`, zero behind. This
requested save point adds only this HANDOFF.md update before ordinary commit and
push; recheck final HEAD and remote alignment on resume. No reconciliation is
currently needed. The unrelated c68f dependency-refresh worktree remains at
`f81c4c2`, untouched. Save-point logs are local-only under
`.superpowers/sdd/2026-11-22-c2-4-handoff-sync-3f97b62/`.

**Verification for this save point:** 85 focused documentation/API and
backlog-adherence/governance unittest checks passed; strict MkDocs, documentation
coverage (41.7% against 40%) and whitespace checks passed. The entry backlog audit
was clean. Mandatory commit hooks, including ty and the full unittest suite,
remain required before push. Fetch again before push and afterward; completion requires
the intended commit on origin, ahead=0/behind=0 and a clean worktree. The current
change is continuity documentation, not a source/package or release change.

**Standing boundaries:** Python 3.12.16, unittest only, standard-library-only
runtime, and uv 0.13.6 remain binding. Its verified executable directory is
`U:/packages/uv/archive-v0/Z9vNgQj2AxZekAv6/uv-0.13.6.data/scripts`.
Native inventory still selects enabled Superpowers 7.0.2 and gz-skills 0.10.1
from skills-first-starter, with actual cached revisions matching their pins.
Duplicate sources and Backplane remain disabled. The sandboxed remote plugin
catalog lookup warned; local owning-plugin inventory and checkout identities
were verified. No plugin refresh, adoption-pin reconciliation or STRICT
acceptance is claimed; cognitive UNKNOWN and recorded Lizard gaps remain open.

Fresh November 22 remote tag/release checks again found no published baseline
-> pending initial unpublished **0.1.0**, governed by BACKLOG's finite vertical
slice. Version mirrors agree; C2.4 is included completed work, while
C3/C4/A1/R1/P1/G1 remain included delivery work. S/F/external adoption/T3.1 remain
outside this bundle. No published contract migration or version increment is
required. Jeff's current request authorizes this handoff and ordinary commit/push;
it does not authorize a tag, package publication, GitHub release, other-project
change, schedule or new child implementation. G1 and release/STRICT gates remain.

## C2.4 plan approved — fresh-session resume, 2026-11-15

**Observed:** 2026-11-15 22:40 UTC, before this requested approval/handoff
save-point commit and ordinary sync. This section supersedes older resume
instructions; retain the older sections as dated history. Jeff approved the
corrected C2.4 plan and requested a fresh handoff and Git sync. No execution
method was selected and no implementation was requested in this checkpoint.

**Resume point:** Read the approved
[C2.4 binding-catalog/validation plan](docs/superpowers/plans/2026-11-15-c2-4-binding-catalog-validation.md)
and its [approved canonical specification](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md)
after normal session-entry authorities. Run strict backlog `audit` and `next`;
expect no findings, no selected child, C2.4 `planned`, **0/5 gates**, and
`action=execute_plan child=C2.4`. The first unresolved checklist item is
**execution-method selection**. Obtain native or subagent-driven execution
before creating the feature worktree, selecting C2.4 or transitioning it to
`in_progress`. Native is recommended because the five tasks share projection
and staged-validation interfaces; that recommendation is not a user selection.
Do not ask for plan approval again. Stop on audit findings or authority drift.

**Review decision preserved:** Task 2 distinguishes generic document-depth
64/65 checks, tested directly through the domain helper, from actual catalog
loading with parameter depth 32/33. Enclosing document depth and catalog-relative
paths remain preserved. The parameter limit prevents a structurally valid
catalog from freely nesting to 64, so no loader-level depth-64 acceptance case
is required. This clarification follows the existing binding-entry tests.

**Approved scope:** Five tasks deliver an immutable SourceBindingCatalog,
whole-document staged public I/O, pure exact-reference/direct/final-transform
compatibility and failure authorization, a mirrored normative schema, and
installed proof/guidance. Loading establishes local validity; explicit
cross-catalog validation establishes measurement compatibility. Algorithm
references stay opaque. C3 owns sample evaluation, A1.4 algorithm execution,
and C4.3 the existing shared convenience API closure. No C2.4 runtime code,
schema, dependency change or delivery evidence exists yet.

**Completed work:** C2.3 remains verified with 4/4 gates and integrated into
main. Its [integration record](.superpowers/sdd/2026-11-15-c2-3-binding/integration.md)
and the preceding handoff section preserve durable proof and local-only evidence
locations. Do not repeat C2.3 gates or recreate its removed branch/worktree.
Its completed selection was cleared through inspected dry-run/digest/apply.
C2.4 approval registration uses the same guarded lifecycle adapter; no child
is selected by this checkpoint.

**Git state at observation:** Main checkout `U:/repos/xp/xplane-fdau`, HEAD
`1b2233218979245ffed31172215911cf12dda21d`, equal to freshly fetched
`origin/main`. The intended save point consists only of BACKLOG.md, the newly
approved C2.4 plan and this HANDOFF.md update. Recheck final HEAD and remote
alignment on resume because this commit will advance them. The unrelated
`C:/Users/Jeff/.codex/worktrees/c68f/xplane-fdau` worktree on
`chore/dependency-refresh-2026-10-18` remains at `f81c4c2`, untouched.

**Verification:** The corrected draft passed 74 focused governance/adherence/
documentation unittest checks, strict MkDocs, whitespace and strict backlog
audit/next; an earlier broader planning pass had 87 checks. Those are planning
results, not delivery gates. This approval/handoff candidate reruns focused
checks and must pass mandatory commit hooks, including ty and the full unittest
suite, before push. Fresh fetch and final ahead=0/behind=0 proof are required
for the requested sync. Raw save-point logs are local-only under
`.superpowers/sdd/2026-11-15-c2-4-approval-handoff-sync-1b22332/`; the committed
plan, backlog and this handoff remain the portable continuity artifacts.

**Standing boundaries:** Python 3.12.16, standard-library-only runtime and
unittest-only tests remain binding. Use uv 0.13.6; its verified directory is
`U:/packages/uv/archive-v0/Z9vNgQj2AxZekAv6/uv-0.13.6.data/scripts`.
Native inventory and checkout revisions still match the preceding handoff's
Superpowers 7.0.2/gz-skills 0.10.1 observations; adoption pins remain older and
unreconciled. Duplicate sources and Backplane remain disabled; no plugin refresh
or adoption alignment is claimed. Heavy selection does not close incomplete
STRICT acceptance, cognitive UNKNOWN/deferred or the recorded Lizard gaps.

No published baseline -> pending initial unpublished `0.1.0`, governed by
BACKLOG's finite C/A/R/P vertical-slice scope through G1. Version mirrors agree;
C2.4/C3/C4/A1/R1/P1/G1 remain delivery work and S/F/external/T3.1 remain outside
this bundle. The current request authorizes this handoff and ordinary commit/
push only. No tag, package publication, GitHub release, other-project edit,
automatic schedule or C2.4 implementation is authorized by this save point.

## C2.3 verified and integrated — fresh-session resume, 2026-11-15

**Observed:** 2026-11-15 21:11 UTC, before this requested handoff/save-point
commit. This section supersedes older current-state and resume instructions;
retain the older sections as dated history.

**Resume point:** C2.3 is complete, verified with **4/4 gates**, and integrated
into clean main. Read AGENTS.md and its authorities, then run the strict backlog
`audit` and `next`. At this observation C2.3 remains selected, so the expected
result is no findings and `action=wait child=C2.3`. There is no unfinished C2.3
implementation or integration step; do not repeat its gates or recreate its
removed feature branch/worktree.

The next dependency-ready product child is C2.4, **binding catalog and pure
cross-catalog validation**, currently `specified`, 0/5 gates, with no plan.
When Jeff requests continuation, use the guarded backlog adapter to clear the
completed selection: preview `select none --expect-current C2.3`, inspect the
diff/audit, then repeat with its printed `--target-sha256` and `--apply`.
Rerun `next`; expect `action=write_plan child=C2.4`. Read its approved canonical
specification and C2.4 acceptance gates in BACKLOG, then use
`superpowers:writing-plans` and `gzs-plan-audit` for a single-child plan and
review it with Jeff. Stop on audit findings or authority drift. This handoff
does not select C2.4, approve its plan, or authorize implementation.

**Durable evidence:** The [completed C2.3 plan](docs/superpowers/plans/2026-11-15-c2-3-source-binding-definition.md),
[completion](.superpowers/sdd/2026-11-15-c2-3-binding/completion.md),
[accepted review](.superpowers/sdd/2026-11-15-c2-3-binding/review.md),
[verification identities/artifact hashes](.superpowers/sdd/2026-11-15-c2-3-binding/verification.json)
and [main integration record](.superpowers/sdd/2026-11-15-c2-3-binding/integration.md)
are committed. The approved design remains
`docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md`.

C2.3 delivers immutable source-binding/transform/failure declarations, exact
reference identity, local graph validation, private staged entry I/O and
installed proof/guidance. The fresh independent review found one Important
parameter-domain error-ordering defect. Eight competing-error subcases
reproduced it before the single correction pass; focused 102-test checks,
850-test full gates, offline hygiene and external Python 3.12.16 wheel proof
passed. No unresolved Critical/Important finding or deferred minor remains.
The review receipt distinguishes four reviewer sandbox temp-directory failures
from successful executor verification. C2.4 owns catalog/schema/public I/O,
measurement resolution/final compatibility/applicability and failure
authorization; C3 owns sample evaluation, A1.4 algorithm execution, and C4.3
the existing shared convenience API closure.

**Integration and local-only evidence:** Main fast-forwarded exactly to verified
`db3c6935158826131333baf02b21ff0f02a51a4e`, then passed frozen sync, offline
lock/backlog checks, both prescribed live-state tests, fresh strict artifacts
and external installed-wheel smoke. Main/branch artifact hashes matched and all
53 pinned source/tool inputs still matched. Commit `f3d45a1` recorded integration
and passed mandatory hooks. The temporary worktree/branch and three successful
owned external proof environments are removed; logged temporary paths are
historical. Do not recreate them for closeout.

All 83 feature execution evidence files were preserved and hash-verified under
`.superpowers/sdd/c2-3-integration-2026-11-15-db3c693/execution/`; detailed
integration logs are in the parent directory. Those raw logs are **local-only**,
unavailable in a fresh clone. The separate handoff/sync logs are local-only under
`.superpowers/sdd/2026-11-15-c2-3-handoff-sync-f3d45a1/`.
The committed integration receipt is portable; its copied raw-report wording
about a local-only integration record refers to the original raw report in that
local evidence directory.

**Checkpoint verification:** This requested save point changes HANDOFF.md only.
Its 26 public-API/documentation unittest checks, strict MkDocs, documentation
coverage (41.5%, minimum 40%) and whitespace checks passed. Mandatory commit hooks,
including ty and the full unittest suite, must pass before push. A fresh fetch
and post-push local/remote alignment check remain required for this save point.

**Git state at observation:** Main checkout `U:/repos/xp/xplane-fdau`, HEAD
`f3d45a1dc7290a0342e72d237a252d5de5a1d74e`, clean and eight commits ahead,
zero behind freshly fetched `origin/main` at
`6fd6cd10ebf144594bfb4ed05b59f84b5080e6b3`. The requested ordinary sync covers
those eight reviewed/planning/integration commits plus this new handoff commit;
recheck final HEAD and remote alignment on resume. The unrelated worktree
`C:/Users/Jeff/.codex/worktrees/c68f/xplane-fdau` on
`chore/dependency-refresh-2026-10-18` remains at `f81c4c2`, untouched.

**Standing boundaries and open loops:** Python 3.12.16 is the sole supported
minor line (`>=3.12,<3.13`); runtime stays standard-library-only and tests use
unittest. Use project-pinned uv 0.13.6 in the process PATH; this host's verified
executable directory is
`U:/packages/uv/archive-v0/Z9vNgQj2AxZekAv6/uv-0.13.6.data/scripts`.
Jeff flagged elapsed time/process overhead during C2.3: use focused checks while
editing and the documented exact-fast-forward main exception, while keeping
mandatory hooks enabled.

Adoption records still pin starter 0.8.0/Superpowers 7.0.1/gz-skills 0.8.3.
Observed native local inventory instead selects enabled
`superpowers@skills-first-starter` 7.0.2 at
`22f0b463e7a5e579904dd6211a520321035526f7` and enabled
`gz-skills@skills-first-starter` 0.10.1 at
`4c836e3db6d43c495863a2090daaea56585a6ea9`; marketplace checkout HEAD is
`6a9437946605c15d5da17b38165d1965fe4ded31`. Duplicate sources and Backplane
remain disabled. No cache/pin/activation refresh was performed or adoption
alignment claimed. Verify fresh-session discovery and provenance; local
inventory succeeded despite a sandbox remote-catalog request warning. Heavy
selection, cognitive UNKNOWN/deferred, recorded Lizard limitations and incomplete
STRICT acceptance remain as documented.

No published baseline -> pending initial unpublished `0.1.0`, under BACKLOG's
finite selected vertical-slice scope. Version mirrors agree; C2.3 completes one
included increment. C2.4/C3/C4/A1/R1/P1/G1 remain; S/F/external/T3.1 remain outside
that bundle. Release readiness remains gated. This request authorizes the fresh
handoff and ordinary commit/push only; no tag, package publication, GitHub release,
other-project edit, automatic schedule or next-child implementation is granted.


## C2.2 plan approved; C2.1 integrated — fresh-session resume, 2026-11-01

**Observed:** 2026-11-01 22:02 UTC, before the requested approval/handoff save
point. This section supersedes older resume instructions and current-state
observations below; retain those sections as dated history. Jeff approved the
corrected C2.2 plan and requested a fresh handoff and ordinary Git sync, with
implementation deferred until after handoff. No execution method was selected.

**Resume point:** Read the approved
[C2.2 measurement-catalog plan](docs/superpowers/plans/2026-11-01-c2-2-measurement-catalog.md)
and its approved canonical specification after the normal session-entry
authorities. Re-run strict backlog `audit` and `next`; expected state is C2.2
`planned`, 0/4 gates, no selected child, and `action=execute_plan child=C2.2`.
The first unresolved plan checklist item is execution-method selection. Obtain
**native** or **subagent-driven** execution before creating a feature worktree,
selecting C2.2 or transitioning it to in_progress. Native was recommended because
the four tasks share validation interfaces; this was not a user selection.
Do not ask for plan approval again. Stop on audit findings or authority drift.
No C2.2 runtime implementation, schema, dependency edit or gate evidence exists.

**Decisions preserved:** Two in-chat plan reviews found three issues, all
corrected before approval. The exact-reference round-trip test belongs entirely
to Task 2, allowing Task 1 to pass independently before public I/O exists.
The construction barrier instruments actual structural-model initializers as
well as builders, with an injected direct-constructor negative control and a
valid-load positive control. Root hashing compares only well-formed declared
hashes, passes a mapping omitting only the root hash to the existing helper,
retains nested hashes, and defers malformed spelling to its semantic position.
Competing-error regressions pin the required precedence. The four tasks deliver
catalog meaning/identity, whole-document staged I/O, the mirrored normative
schema, then installed proof/guidance. The approved development-only
`jsonschema==4.26.0` declaration is still future implementation work; that
version already exists transitively in the lock. Runtime remains stdlib-only.
Shared convenience APIs remain deferred to C4.3; no new public resolver,
provider content or acquisition execution is authorized by this child.

**C2.1 completion:** C2.1 is verified with 4/4 gates and integrated into main.
The [completed plan](docs/superpowers/plans/2026-11-01-c2-1-measurement-definition.md),
[completion](.superpowers/sdd/2026-11-01-c2-1-definition/completion.md),
[accepted review](.superpowers/sdd/2026-11-01-c2-1-definition/review.md),
[verification identities](.superpowers/sdd/2026-11-01-c2-1-definition/verification.json)
and [main integration record](.superpowers/sdd/2026-11-01-c2-1-definition/integration.md)
are committed. Independent task/fix/whole-branch review findings are closed.
Full offline hygiene and external Python 3.12.16 wheel-only smoke passed.
Main fast-forwarded exactly to reviewed branch HEAD `081538c`, then passed
frozen sync, lock check, strict backlog audit, both live-state tests, fresh
strict artifacts and external wheel smoke; both artifact hashes matched the
reviewed branch. All 141 recorded raw inputs still match. Integration record
commit `c390e20` passed mandatory hooks. Do not repeat this completed work.

All 146 C2.1 feature evidence files were preserved and hash-verified on main
before temporary worktree/branch removal. The raw plan ledger at
`.superpowers/sdd/2026-11-01-c2-1-definition/execution/progress.md` and detailed
integration evidence at `.superpowers/sdd/c2-1-integration-2026-11-01/` are
**local-only**, unavailable in a fresh clone. A newline-only difference in a
committed review report was handled by retaining canonical main bytes and
preserving original feature bytes separately. Successful external artifact
environments were removed; their logged paths are historical. The C2.1 feature
worktree/branch no longer exists and must not be recreated for closeout.

**Git state at observation:** Main checkout `U:/repos/xp/xplane-fdau`, HEAD
`c390e209025d1c169f0b6b098d9e6aa9032996d3`, ten commits ahead and zero behind
freshly fetched `origin/main` at `0019d129b5eb20922d39709b7443a171139e59b6`.
This requested sync publishes the reviewed C2.1 work plus a later C2.2 approval/
handoff commit; recheck final HEAD, clean status and remote alignment on resume.
The only new checkpoint edits are this handoff, the approved C2.2 plan and its
BACKLOG registration/planned state. The unrelated dependency-refresh worktree
`C:/Users/Jeff/.codex/worktrees/c68f/xplane-fdau` remains on
`chore/dependency-refresh-2026-10-18` at `f81c4c2`, untouched.

**Verification:** The approval/handoff candidate passed 54 focused model/
governance/adherence/documentation unittest checks, strict MkDocs and whitespace
checks. Approval used an inspected dry-run/digest/apply transition with a clear
post-change audit and no selected child. Fresh strict audit/next found no
findings and returned `execute_plan C2.2`. The save-point commit must also pass
mandatory hooks, including ty and full unittest, before this requested push;
no hook may be bypassed. These planning checks close none of C2.2's gates.

**Standing boundaries:** Python 3.12.16, standard-library-only runtime and
unittest-only testing remain binding. Native plugin identities, enabled states
and actual revisions matched reviewed starter 0.8.0, Superpowers 7.0.1 and
gz-skills 0.8.3 during this session; verify fresh-session discovery without
refreshing shared caches. Heavy remains selected, Backplane disabled,
cognitive analysis UNKNOWN/deferred, recorded Lizard limitations open and
STRICT acceptance incomplete. G1 and release gates remain waiting. This request
authorizes ordinary commit/push only; no tag, publication, release, other-repo
edit, automatic schedule or C2.2 implementation before the deferred resume.

## C2.1 plan approved — fresh-session resume, 2026-11-01

**Observed:** 2026-11-01 16:59 UTC, during the requested approval checkpoint,
fresh handoff and ordinary Git sync. This section supersedes older resume
instructions; retain the sections below as dated history. Jeff explicitly
approved the corrected C2.1 plan. The execution method has not been selected.

**Resume point:** Read the approved
[C2.1 measurement-definition plan](docs/superpowers/plans/2026-11-01-c2-1-measurement-definition.md)
and its approved canonical specification after the normal session-entry
authorities. Re-run backlog `audit` and `next`; expected state is C2.1
`planned`, 0/4 gates, no selected child, and `action=execute_plan child=C2.1`.
The tool's lifecycle recommendation does not supply the missing execution
choice. Obtain **native** or **subagent-driven** execution before creating the
feature worktree, selecting C2.1, or transitioning to in_progress. Native was
recommended because the four tasks share validation and wire interfaces; that
recommendation was not a user selection. Do not ask for plan approval again.
Stop on audit findings or authority drift. No runtime implementation or gate
evidence has been created for C2.1.

**Decisions preserved in the plan:** Two plan reviews identified and resolved
three issues. C2.1 keeps measurement-owned private entry serialization and
public read-only definition hashes, leaving contracts unchanged. Integration
of the shared convenience APIs remains an explicit C4.3 public API closure
obligation; the broader architecture/API tension is not claimed resolved.
Raw entry readers validate plain field mappings through shape, domain, hash,
semantics, then model construction; competing-error and build-barrier tests
must prove this order. Constructor signatures place required fields first,
then optional numeric/enumeration; validation retains its independent semantic
field order. Catalogs, schemas and public family loaders remain C2.2 work.

**Git state at observation:** Main checkout `U:/repos/xp/xplane-fdau`, HEAD
`b6f9c820019fc863dbecf030184f18efbc116377`, equal to freshly fetched
`origin/main`. This sync will create a later commit; recheck HEAD, status and
remote alignment on resume. The intended save point contains only the new
approved plan, its BACKLOG registration/planned state, and this handoff. No
C2.1 feature worktree exists. The unrelated
`C:/Users/Jeff/.codex/worktrees/c68f/xplane-fdau`, branch
`chore/dependency-refresh-2026-10-18`, remains at `f81c4c2`, untouched.

**Verification:** The approval-record candidate passed 71 focused governance,
adherence and documentation unittest checks. Strict backlog/next found no
findings and returned execute_plan C2.1. Strict MkDocs passed after correcting
one repository-only BACKLOG link in the plan; its initial failed run remains
an observed correction, not a pass. `git diff --check` passed. Mandatory
commit hooks remain enabled, including ty and the full unittest suite; this
requested sync must pass them before publication. Planning checks are not
delivery evidence and close none of C2.1's four gates.

**Standing boundaries:** C1.5 remains verified and integrated with 4/4 gates;
do not repeat it or the completed November 1 refresh. The preceding handoff
section links its durable evidence and identifies local-only receipts. Python
3.12.16, standard-library-only runtime and unittest-only testing remain
binding. Session-entry native inventory and actual checkout revisions matched
the reviewed starter 0.8.0, Superpowers 7.0.1 and gz-skills 0.8.3 pins; verify
fresh-session discovery again without refreshing shared caches. Heavy remains
selected, Backplane disabled, STRICT acceptance incomplete, cognitive analysis
UNKNOWN/deferred, and recorded Lizard limitations open. G1 and release gates
remain waiting. This request authorizes ordinary commit/push only; no tag,
publication, release, other-repository edit or automatic schedule is granted.

## C1.5 integrated — fresh-session resume, 2026-11-01

**Observed:** 2026-11-01 15:51 UTC, before this requested fresh handoff/sync.
This section supersedes older resume points and current-state observations;
retain the sections below as dated history. Jeff approved C1.5's plan and
native execution with independent review, selected local integration, and now
requested this fresh handoff and ordinary Git sync. No release authority was
granted.

**Resume point:** C1.5 is complete, verified with **4/4 gates**, and integrated
into main. No child is selected. Fresh strict audit found no findings; `next`
reports `action=write_plan child=C2.1`. C2.1 remains specified with 0/4 gates
and no implementation plan. After reading AGENTS.md and its authorities and
rerunning audit/next, read the approved canonical specification linked from
BACKLOG and draft a single-child C2.1 measurement-definition plan with
`superpowers:writing-plans` and `gzs-plan-audit`. Obtain plan approval and an
execution choice before selecting or implementing C2.1. C1.5's execution
approval does not authorize C2.1 implementation. Stop on audit findings or
authority drift. Do not repeat the refresh, C1.4, C1.5 or their completed gates
merely because the session changes; compare relevant inputs and evidence first.

**Git state at observation:** `U:/repos/xp/xplane-fdau`, clean `main` at
`31931da285683e69f0b835b74b2a5968873af65e`
(`docs: record verified C1.5 main integration`), six commits ahead and zero
behind freshly fetched `origin/main` at
`82b1e81a42eab27c47037bc1dc47c4b4378b9476`. This requested sync will create
a later HEAD; recheck local/remote state on resume. The C1.5 temporary worktree
and branch are removed. The unrelated worktree
`C:/Users/Jeff/.codex/worktrees/c68f/xplane-fdau`, branch
`chore/dependency-refresh-2026-10-18`, remains at `f81c4c2`, untouched.

**Delivered boundary:** C1.5 adds the owned `ValidityState` and `QualityFlag`
enums in `xplane_fdau.measurements`, private strict validity/quality-array
validation, installed smoke coverage and the
[reference guide](docs/reference/measurement-quality.md). Empty quality does
not infer validity. Complete sample compatibility, catalog authorization,
lineage and family loaders remain later C2/C3 work; the standalone enums do
not claim those validations. C2.1's C1.3 and C1.5 prerequisites are verified.

**Durable evidence:** The
[completed C1.5 plan](docs/superpowers/plans/2026-11-01-c1-5-validity-acquisition-quality.md),
[completion](.superpowers/sdd/2026-11-01-c1-5-quality/completion.md),
[review](.superpowers/sdd/2026-11-01-c1-5-quality/review.md), four gate receipts
and [main integration record](.superpowers/sdd/2026-11-01-c1-5-quality/integration.md)
are committed. Independent static whole-branch review found no Critical,
Important or Minor findings. The reviewer's sandbox could not execute its uv
checks; executor evidence supplies the observed execution results.

The 709-test suite passed through mandatory hooks; focused feature/API/import/
documentation tests, strict MkDocs, full offline hygiene and external Python
3.12.16 wheel-only smoke passed. Main fast-forwarded exactly to reviewed branch
HEAD `227756a4ace67d7b5bee7849b0e92469f94c6837`, then passed frozen all-group
sync, lock check, strict backlog audit, both live-state tests, fresh strict
artifacts and external wheel smoke. All wheel/sdist hashes match the reviewed
branch. Later changes are integration records only.

The first main raw-input comparison found one newline-only difference in
`mkdocs.yml` (one branch CRLF became canonical LF; Git content was identical).
The required **full offline hygiene fallback on main passed** before cleanup.
The other 207 inputs matched byte-for-byte; main's canonical 208-input snapshot
remained stable. See the integration record rather than treating the original
branch's raw configuration hash as main's current byte baseline.

**Local-only evidence:** All 92 feature receipt/execution files were copied
and hash-verified on main before worktree removal. Raw execution directories
under `.superpowers/sdd/2026-11-01-c1-5-quality/` and the detailed integration
receipt `.superpowers/sdd/c1-5-integration-2026-11-01/integration.json` and its
`main-inputs.json` are local-only, unavailable from a fresh clone. Successful
external artifact environments and hygiene artifact pairs were removed;
their recorded paths are historical, not existing inputs. No C1.5 worktree or
temporary branch needs recreating for closeout.

**Tooling and remaining boundaries:** The reviewed November 1 tool baseline
is unchanged: Python 3.12.16, uv/uv_build 0.13.6, Ruff 0.17.3 and ty 0.0.95;
runtime requirements remain empty and support stays `>=3.12,<3.13`. Native
inventory and actual source revisions were rechecked: starter 0.8.0,
Superpowers 7.0.1 and gz-skills 0.8.3 match the reviewed pins in
`.skills-first/bundle.lock.json` and the
[refresh review](docs/reviews/2026-11-01-coordinated-refresh.md). Verify actual
fresh-session discovery again on resume; do not update caches or user defaults
as a planning prerequisite. Heavy remains selected and Backplane disabled.
Cognitive analysis remains UNKNOWN/deferred, recorded Lizard acceptance
limitations remain open, STRICT starter acceptance is incomplete, and G1 and
release gates still wait. The known starter Windows path-separator status
false positive is not authority to delete the sole project template skill or
patch shared caches. This handoff/sync closes none of those gaps and creates
no automatic schedule, tag, package publication or release authority.

## Coordinated refresh locally integrated — 2026-11-01

**Observed:** 2026-11-01 13:37 UTC, before this requested handoff/sync.
This section supersedes older current-state and tooling observations below;
retain those sections as history. Jeff authorized the coordinated refresh,
selected local integration, and subsequently requested this handoff and ordinary
Git sync. No release authority was granted.

**Resume point:** The refresh is complete and locally integrated. No product
child is selected. The strict backlog audit has no findings; `next` reports
`action=write_plan child=C1.5`. C1.5 remains specified with 0/4 gates. After
session-entry authorities and a fresh audit/next, read the approved canonical
contract specification linked from BACKLOG and draft its single-child C1.5
plan with `superpowers:writing-plans`. Obtain plan approval before selecting
or implementing it. Stop on audit findings or authority drift. Do not repeat
the refresh, C1.4, or their completed verification merely because the session
changes; compare relevant inputs and evidence first.

**Git state at observation:** Main was clean at
`fdf9d7b18944c6b7eac89e5dec9b17768f6ee6d8`
(`chore: refresh toolchain and project-scoped starter adoption`), one commit
ahead of freshly fetched `origin/main`. This handoff's sync will create a later
HEAD; recheck local/remote state on resume. The temporary refresh worktree and
branch were removed only after exact fast-forward and main verification passed.
The unrelated worktree at `C:/Users/Jeff/.codex/worktrees/c68f/xplane-fdau`,
branch `chore/dependency-refresh-2026-10-18`, remains at `f81c4c2`, untouched.

**Verified baseline:** Python 3.12.16; uv/uv_build 0.13.6; Ruff 0.17.3;
ty 0.0.95; setup-uv 10.3.3. Runtime dependencies remain empty and support stays
`>=3.12,<3.13`. Ten locked packages were updated. Four older transitives remain
explained by Wily/Radon constraints. The old Python download-catalog override
was removed after disposable provisioning proved uv's built-in catalog works.
That temporary Python copy was removed; existing Python aliases, PATH and the
Windows registry were unchanged.

Starter 0.8.0 is selected at `e0b752fcc13b87ec7868fe0b0f85badefdb6bf52`;
Superpowers 7.0.1 at `2ce8aa15d05bd57213e6f746f953aafb7ded7a8b` and gz-skills
0.8.3 at `d6acc26e28ca1c4f43e5bb46d8973021d7d006c3` were verified through
native inventory, actual checkouts and fresh-session discovery. Project-local
overrides suppress duplicate sources; user configuration stayed byte-identical.
Heavy selection and disabled Backplane are unchanged. The local installed
pre-commit launcher now uses the current checkout's locked/all-group uv
environment, rather than a hard-coded main path; all four hooks remain enabled.

**Evidence:** The committed
[refresh review](docs/reviews/2026-11-01-coordinated-refresh.md),
[specification](docs/superpowers/specs/2026-11-01-coordinated-refresh-design.md)
and [completed crosscutting plan](docs/superpowers/plans/2026-11-01-coordinated-refresh.md)
record scope, provenance, failures and corrections. Complete offline hygiene,
all commit hooks, independent review, 693 external source unittest tests and
wheel-only smoke passed. Final audit covered 133 packages with zero known
vulnerabilities/adverse statuses. A rebuilt sdist produced an identical wheel.
Main passed frozen all-group sync, lock check, backlog audit, both live-state
tests, fresh strict artifacts and external installed-wheel smoke. Its artifact
hashes exactly match the verified branch.

The integration receipt is
`.superpowers/sdd/coordinated-refresh-2026-11-01/integration.json`; 55 execution
receipt files were copied and hash-verified there before worktree removal.
These receipts are **local-only**, unavailable from a fresh clone. Successful
matrix and main artifact environments were removed after verification; their
recorded paths are historical, not existing inputs.

**Open limitations:** Starter `status` has an upstream Windows path-separator
false positive (`duplicate template update skill at .agents/skills`). Do not
delete the sole project skill or patch shared caches to silence it; managed
bytes, actual sources and native discovery passed independently. Cognitive
analysis remains UNKNOWN/deferred, existing Lizard acceptance limitations remain
open, STRICT starter acceptance is incomplete, and G1/release gates still wait.
The refresh and ordinary sync close none of those gates. No automatic schedule,
upstream issue/PR submission, tag or package publication is authorized.

## C1.4 locally integrated — 2026-10-26

This section supersedes the earlier C1.4 plan-review resume point below.
Jeff approved the plan and inline execution, authorized local baseline
checkpoints, accepted installed Superpowers 7.0.1 for the remainder after the
shared cache changed, and selected option 1: local integration.

C1.4 is **verified, 4/4 gates**, with accepted independent review. Main
fast-forwarded exactly to reviewed branch HEAD
`c754adfe6a7e82ac6a66190bfbbfc70b7f8870d2`; subsequent changes are integration
records only. The temporary C1.4 worktree and branch were removed after main
verification passed. No child is selected. The next local action is to review
and write a single-child C1.5 implementation plan from the approved canonical
specification; C1.5 remains specified with 0/4 gates. Do not repeat C1.4.

The branch passed 691 external source unittest tests, full offline hygiene,
strict documentation/artifacts and wheel-only smoke on Python 3.12.16. Main
passed frozen offline all-group sync, lock check, backlog audit, both live-state
tests, a fresh strict artifact pair and external wheel-only smoke. All 130
relevant input hashes and both artifact SHA-256 hashes match the verified
branch. Exact evidence is in
[the integration receipt](.superpowers/sdd/2026-10-26-c1-4-timing/integration.md),
alongside the committed completion/review/gate receipts and input manifest.
Raw execution logs were copied and hash-verified on main before worktree removal;
they remain local-only under that receipt directory's `execution/` subdirectory.

The earlier maintenance, README and Lizard work is preserved in baseline
`a2ef12d`. The unrelated dependency-refresh worktree at
`C:/Users/Jeff/.codex/worktrees/c68f/xplane-fdau`, branch
`chore/dependency-refresh-2026-10-18`, remains untouched. Cognitive analysis
remains deferred, STRICT starter acceptance remains incomplete, Backplane stays
disabled, and G1/release gates remain waiting. No push, tag or publication was
authorized by local integration. Recheck native plugin sources on resume;
this session's bounded source exception did not update shared bundle pins.

## Fresh-session resume — C1.4 plan review, 2026-10-26

**Observed:** 2026-10-26 21:46 UTC. Jeff explicitly requested this handoff for a
fresh session. This section supersedes older resume instructions and current-state
claims below; retain the older sections as dated history.

**Resume point:** Review the existing [C1.4 implementation plan](docs/superpowers/plans/2026-10-26-c1-4-clock-domains-utc-anchors-simulator-timing.md).
It is a **draft**, already written, audited and explained in chat. Jeff asked to
write the plan and then to review it here; neither message approved implementation
or selected an execution method. Native execution was recommended because the
five tasks share validators and wire readers; it was not selected. No C1.4 code,
worktree, selection, lifecycle transition or acceptance gate has been created.

**First concrete action:** Read AGENTS.md and its governing authorities, then run
the backlog audit and next action through the project's required uv version.
Read this draft and the approved canonical specification's timing/public-API
sections, then continue the user's plan review and obtain the still-pending plan
approval/execution choice. Expected current result: audit has no findings, no
child is selected, and C1.4 is `specified`, 0/4 gates. The tool still recommends
`write_plan C1.4` because the draft is unapproved/unlinked; **do not rewrite or
duplicate the existing plan**. Stop on audit findings or material authority drift.

The [approved canonical specification](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md)
already supplies implementation authority for the design, not approval of this
draft execution plan. Its C1.4 requirements are clocks/readings, exact UTC,
checked comparison/differences, and explicit anchor/source/simulator timing.
The draft records two implementation choices for review: acquisition phase stays
a closed string without moving its future bindings enum into contracts; matching
an enclosing observation's producer uses a private context check, with record
integration remaining C3.1. No new product design or repeated brainstorming is
needed unless review identifies an actual specification gap.

### Workspace and pending execution prerequisites

- Worktree: `U:/repos/xp/xplane-fdau`, branch `main`, HEAD
  `8bcef360b2728ea4c07b3d41874bc3dd661f051f`. The tree is dirty and the index is
  empty. The verified dependency refresh, documentation changes, Lizard evidence
  and C1.4 draft are **uncommitted**. Preserve all of them.
- The unrelated worktree
  `C:/Users/Jeff/.codex/worktrees/c68f/xplane-fdau`, branch
  `chore/dependency-refresh-2026-10-18`, remains at `f81c4c2`; leave it alone.
- Before feature execution, establish the clean reviewed baseline and temporary
  C1.4 worktree described by the draft. Do not silently stash, discard, commit or
  absorb the pending maintenance into the feature. A save/integration route is
  still pending; this handoff authorizes neither Git sync nor a commit/push.
- Keep Python 3.12, stdlib-only runtime, unittest-only testing, and all Python
  execution through locked/all-group uv. Preserve mandatory hooks.
- Cognitive analysis is explicitly deferred. STRICT starter acceptance remains
  incomplete; Backplane stays disabled. C1.4 planning does not close those gaps,
  select another child, or grant a release/tag/publication exception.

### Completed work to preserve, not repeat

**Python/tool refresh:** Jeff authorized bringing dependencies current. The
working tree now selects Python **3.12.16**, ty **0.0.92**, and 19 updated packages,
including Material 9.8.0 and the documentation plugins. Four older transitive
packages remain constrained by Wily/Radon: colorlog, mando, Plotly and Radon.
Runtime dependencies remain empty; uv/uv_build remain 0.13.5. Project uv config
pins Astral's immutable download catalog for the newer Python patch, with CI
aligned to 3.12.16. The shared Python minor-version junction was restored to its
original 3.12.15 target; FDAU's own environment uses exact 3.12.16.

Refresh/hygiene child commands now retain `--all-groups`. An external console
test now selects its actual interpreter using `--no-project`; its stderr
assertion was preserved. These fixes were necessary for reliable verification.
Final offline hygiene passed, including all-files Ruff/format/ty/full unittest,
backlog/docs and fresh strict artifacts. External source verification passed
**656 tests in 368.399 seconds** on Python 3.12.16; wheel-only smoke passed.
Native uv audit reported **133 packages, zero vulnerabilities/adverse statuses**;
installed consistency checked 129 packages. Independent scoped review found no
actionable findings. Initial failed attempts remain recorded, not relabeled.

The complete local receipt is
`.superpowers/sdd/dependency-update-2026-10-26/result.json`; its final candidate
hashes bind 12 changed files. It also proves the six earlier edited files were
preserved byte-for-byte before this new handoff text. The initial failed matrix
directory `C:/Users/Jeff/AppData/Local/Temp/xplane-fdau-matrix-xs3vbn43` was retained
for diagnosis; successful final temporary directories were safely removed.
Prior exact-commit CI describes committed HEAD, not these uncommitted inputs.
Do not repeat the full refresh or full gates merely because the session changes;
check evidence age and relevant input drift first.

**Lizard:** [Upstream PR #530](https://github.com/terryyin/lizard/pull/530) was
explicitly authorized and submitted. Read-only handoff verification found it open
and unmerged at head `2948b38ed0bf70c5a4c39163b45dfa50c3020314`. Its reviewed patch
discovers all ten omitted methods across the four FDAU error scopes, with 1,528
functions and unchanged prior scores. Released/installed Lizard 1.24.3 remains
unchanged. Upstream review and reviewed analyzer adoption remain pending. The
[qualification](docs/reviews/2026-10-26-lizard-inline-qualification.md) and
[portable patch](docs/reviews/2026-10-26-lizard-inline-suites.patch) are durable
untracked files; retain them. Do not submit a duplicate PR or reformat FDAU to
accommodate the parser. Upstream broad testing had five unavailable-framework
import errors; the passing 128-reader-test result is not a full upstream pass.

**README:** FDAU and FDIU are now expanded as Flight Data Acquisition Unit and
Flight Data Interface Unit, with the virtual role explained. This edit is also
uncommitted.

### Starter and tool observations — verify afresh

The project lock/config still selects starter **0.6.0** at
`c0a6945b2170e1cf5bee3e80738916f5b62d13a5`, SP 7.0.0 at `bb92a77`, and gz-skills
0.8.0 at `75bcd11`; the marketplace checkout matches that starter SHA. At this
handoff, native inventory and actual SP checkout again report **7.0.0**; the
7.0.1 cache path seen during planning is now absent. The session advertisement
and installed observations changed during the conversation. The draft's 7.0.1
observation is dated planning evidence, **not a current installation claim**.
Verify ID/version/enabled state, actual checkout and fresh-session discovery
before choosing workflow instructions. Do not edit caches or create a private
marketplace as a workaround.

Jeff correctly challenged the claim that starter guidance required retaining
old component versions. The live check found released starter 0.6.0 still latest,
while published main `35ac0578dab0c7b603a9545d9b6b630ee006e551` identified itself
as **0.7.0 unreleased**, selected SP 7.0.1, and still pinned gz-skills 0.8.0.
Its guidance recommends independent latest-stable component review; gz-skills
0.8.3 was the latest component release. FDAU's shared-source/provenance policy
still needs reconciliation with an explicitly reviewed target. The assistant's
earlier explanation was too categorical; do not repeat it as upstream policy.
No starter/plugin adoption was applied by this session's dependency refresh.

The uv executable also reported 0.13.1 temporarily while the project required
0.13.5. Plan verification succeeded with the cached isolated command prefix
`uv tool run --offline --from uv==0.13.5 uv run --offline --locked --all-groups`.
At handoff, normal `uv --version` reports 0.13.5 again. Recheck origin/version;
do not bypass uv with direct Python or weaken `required-version`.

### Plan verification and local evidence

Draft plan SHA-256:
`ba883a719715201b4df360e988c752086053208e2f119593ad037130a9635be5`.
Plan audit found no missing/drifted scoped requirement. Backlog audit, 18
documentation/API tests, strict MkDocs and whitespace checks passed. Drafting
evidence is `.superpowers/sdd/2026-10-26-c1-4-timing-plan/plan-audit.json` and its
sibling logs. No implementation tests for C1.4 have run because no implementation
exists.

All `.superpowers/sdd/` records and preserved temporary environments are
**local-only**. Keep this workspace/evidence when starting the fresh session;
they are not available from a fresh Git clone. Relevant earlier receipt roots
are `dependency-review-2026-10-26/`, `dependency-update-2026-10-26/`,
`2026-10-26-c1-4-timing-plan/`, and
`2026-10-25-strict-heavy-starter-onboarding/` beneath that directory. The plan,
Lizard qualification and patch are durable project files but remain untracked.

Suggested next workflows: project `backlog-status`, `gzs-session-handoff` resume,
`gzs-plan-audit` if the plan changes, then the user's chosen execution workflow
after approval and baseline reconciliation. This request writes handoff text
only; it performs no implementation, Git sync, plugin update or release.

## Lizard remediation candidate — 2026-10-26

Jeff deferred cognitive analysis and requested the four Lizard errors be
addressed. A reviewed upstream parser patch now discovers all ten omitted
protocol methods: FDAU qualification finds 1,528 functions, zero discovery
errors, and no changes to prior function names, lines or scores. See the
[qualification and portable patch](docs/reviews/2026-10-26-lizard-inline-qualification.md).
Jeff subsequently authorized upstream submission. The patch is now
[Lizard PR #530](https://github.com/terryyin/lizard/pull/530), from
`ahuimanu:fix/python-inline-suites` at `2948b38`. The installed Lizard 1.24.3
remains unchanged; upstream review and reviewed analyzer adoption remain the
delivery path. Cognitive remains deferred/UNKNOWN and STRICT acceptance incomplete.

## STRICT acceptance continuation — 2026-10-26

The integrated candidate remains `8bcef36`. Read-only GitHub inspection now
confirms exact-commit CI run `40251399123`: quality (656 tests), artifacts and
installed-wheel all passed. Native pip-audit also passed the exact hashed lock
export with a fresh isolated HTTP cache: 128 applicable dependencies, zero
skipped and zero known vulnerabilities. Its old default-cache path hangs in
temporary-file creation; preserve that cache and use the recorded isolated-cache
invocation. No dependency or source change was needed.

The [current acceptance record](docs/reviews/2026-10-25-strict-heavy-starter-adoption.md#current-acceptance-continuation-october-26-2026)
contains commands, hashes, CI links and diagnostic limits. This supersedes older
claims below that network proof and exact-commit CI are unobserved. Cognitive
extraction/shared integration and four Lizard discovery errors remain open;
STRICT acceptance is incomplete. Backplane remains separately deferred. This
continuation performs no commit, push, workflow dispatch or release.

## Local integration complete — resume-session closeout

The onboarding implementation is locally integrated into main at `9a71569`.
The disposable onboarding worktree and temporary branch were removed after
main verification. Do not recreate them or repeat completed remediation.
Jeff directed this durable integration; STRICT acceptance remains incomplete.
The approved specification remains
`docs/superpowers/specs/2026-10-11-skills-first-native-adoption-design.md`;
the plan's Task 7 step 8 records this subsequent integration direction.

The live release review still selects published starter v0.6.0 and its SP
7.0.0/gz-skills 0.8.0 bundle. Upstream SP 7.0.1 and gz-skills 0.8.3 are newer
components; no independent pin substitution was authorized or applied.
Shared plugins live outside the worktree. Main now has the project routing,
synced uv-managed environment and uv-only hook pointing to main. Its old
Superpowers discovery junction was detached nonrecursively; the rollback
checkout target remains intact. Native inventory verifies the selected sources
enabled and competing sources/Backplane disabled. This active session's earlier
skill advertisement is not fresh-session discovery proof for main.

Preserve the ignored execution evidence under main's
`.superpowers/sdd/2026-10-25-strict-heavy-starter-onboarding/`, including the
original main files. Do not repeat completed mutation/coverage remediation.
Cognitive-library integration, four Lizard discovery omissions, network audit
proof and exact-commit CI remain open. This integration is no STRICT acceptance,
product-child completion, Git push, tag or release claim.

The fresh mandatory hook suite, whole-source Ruff/format and ty passed before
integration. Main's exact fast-forward, frozen all-groups sync, lock check,
backlog audit, two live-state tests, strict docs, fresh source-independent
artifacts, strict metadata/inventory and external uv wheel-only smoke passed.
Local-only results and hashes are in
`.superpowers/sdd/2026-10-25-strict-heavy-starter-onboarding/integration-main-verification.json`;
the copied-evidence manifest and `integration-main-resume-originals/` preserve
the original main edits. The unrelated dependency-refresh worktree is retained.
This closeout adds only documentation; its final save runs main's mandatory
hooks. No remote operation occurred. The remaining onboarding work is the open
acceptance proof above, not another installation or integration.

## Restart after workflow failure — 2026-10-26

Observed **2026-10-26 00:27 UTC**. Jeff requested this handoff and a fresh start
after the agent repeatedly confused specification authority, integration timing
and approval. This section supersedes the older resume instructions below.
No merge, push, PR, tag or release occurred. This handoff performs no upgrade.

**Objective:** Complete the mandatory template alignment. First resolve the
Superpowers source/version concern and explain the governing specification
clearly; do not start another implementation slice or repeat completed work.

**Workspace:** The agent owns the existing feature worktree:
`U:/repos/xp/xplane-fdau/.worktrees/strict-heavy-onboarding`, branch
`chore/strict-heavy-onboarding`, source HEAD
`528ff96381e69219005950ad267374540e63c8d8`
(`fix: enforce collection shape limits and uv verification paths`). The tree
was clean before this handoff; the new handoff text is uncommitted. Do not ask
Jeff to reopen or manage a different worktree. Main remains at `3a5211b`, with
its preserved HANDOFF/design/approved-step-document edits. The unrelated
dependency-refresh worktree remains at `f81c4c2` and is outside scope.

### Governing specification and source selection

The work was **not performed without a specification**. The approved semantic
authority is [Skills-first Native Adoption Design](docs/superpowers/specs/2026-10-11-skills-first-native-adoption-design.md),
whose metadata records Jeff's October 25 approval. Its lines 28–31 explicitly
permit independent work while the cognitive prerequisite is unavailable, without
claiming STRICT acceptance. The approved executable steps are in
[Strict Heavy Starter Onboarding](docs/superpowers/plans/2026-10-25-strict-heavy-starter-onboarding.md).
Its Task 7 step 8 currently says “Finish only after acceptance.” Do not substitute
vague references to a “plan” for identifying the source specification and the
exact requirement. Neither tests nor skill invocation certify acceptance.

The feature bundle and native configuration select released starter **v0.6.0**,
revision `c0a6945b2170e1cf5bee3e80738916f5b62d13a5`, whose catalog pins
**Superpowers 7.0.0**, revision `bb92a77741419a4ab5f06e711a283343f1ada0c3`,
and gz-skills 0.8.0. Backplane is disabled. The prior
[adoption review](docs/reviews/2026-10-25-strict-heavy-starter-adoption.md)
already knew SP 7.0.1 and gz-skills 0.8.3 existed, but retained the reviewed
released catalog instead of substituting independent components. The design
also records an earlier observation of unreleased starter main selecting SP
7.0.1. These are dated observations, not a new latest-release review.

**Jeff's unresolved concern:** Why is 7.0.1 not active here, and is Superpowers
actually being followed? A cached 7.0.1 copy exists under
`C:/Users/Jeff/.codex/plugins/cache/xplane-health-skills-first/superpowers/7.0.1`,
at `2ce8aa15d05bd57213e6f746f953aafb7ded7a8b`. Its presence does not activate
it for FDAU. The active feature source remains the starter-selected 7.0.0.
The session's advertised skill catalog is still main-derived; selected installed
7.0.0/0.8.0 sources were read explicitly. Do not claim a fresh discovery from
that file inspection, silently use main's older skills, or modify managed caches.

**First concrete action on resume:** Read this section and the governing spec,
then verify actual native source selection from the feature directory. Use the
project `update-gz-template` guidance for a bounded read-only check of published
starter/component releases and compare the reviewed bundle with SP 7.0.1. Report
why the current pin exists and whether it still meets Jeff's current direction.
Do not repeat the full tool refresh or silently upgrade one component under
the old bundle. A review request is not an instruction to edit caches, activate
another project's source, or change user defaults. Own the source reconciliation.

### What failed in this session

- The agent did not name and distinguish the approved specification clearly.
- It proposed a draft PR to obtain CI because `ci.yml` runs on main pushes and
  PRs, then presented Superpowers' optional finishing routes while STRICT
  acceptance was still incomplete. Superpowers offers local merge, push/PR or
  keep-as-is; it does not mandate a PR or draft status.
- Jeff initially answered yes to feature push/draft PR, then selected **1**
  (local merge) after the discussion of those alternatives. Local integration
  is his latest selected route. The agent repeatedly asked whether that changed
  acceptance timing, then alternated between saying it would merge and saying
  it was holding. It did not execute either route. Do not ask Jeff to repeat
  his basic choice merely because a new session began, or treat that choice as
  evidence that STRICT acceptance passed. Reconcile the specification's open
  requirements and the recorded integration direction consistently before acting.
- One external smoke setup used a relative receipt path from Temp. PowerShell
  continued after the read failed and uv created an unintended empty Temp/.venv.
  Its exact path, creation time, contents and absence of links were verified;
  only that newly created empty environment was removed. Absolute paths and
  fail-fast PowerShell corrected the retry. No direct Python fallback occurred.

### Verified implementation and evidence — do not redo

Commit `528ff96` corrects the general 65,535 collection ceiling to
`ContractShapeError` before element domain/semantic validation, as Jeff explicitly
selected. Constructors and nested readers share the check. Semantic minima and
declaration-specific lengths remain distinct. It also routes external matrix
source/wheel commands and installed-smoke console children through uv, preserving
external installed origin, and adds only five individually approved public Git
pin false positives to the secrets baseline. Existing entries/settings/timestamp
were structurally verified unchanged. Independent bounded review found no defect.

The existing local-only execution workspace is
`.superpowers/sdd/2026-10-25-strict-heavy-starter-onboarding/`:

- `continue-acceptance-current.json` binds the exact source HEAD, results,
  source hashes, artifacts and remaining prerequisites.
- Mandatory installed uv-only hooks passed Ruff, format, ty and full unittest:
  `continue-commit.log`. No hook was bypassed.
- `continue-coverage.log/json`: **656 tests passed**, 304.238 seconds;
  statement coverage **95.31%**, branch **92.37%**, combined **94.52%**.
- `continue-mutation-complete.json/log`: a **fresh complete** native batch,
  baseline 79 tests, **1,430 normal jobs: 1,316 killed, 114 survived**, zero
  abnormal/incompetent executions. Raw exit 1 is preserved. Every survivor has
  an individually bounded equivalence rationale; none is unmatched in
  `continue-mutation-review.json`. The mapping checks mutation and surrounding
  diff context; shifted contexts are in `continue-manual-dispositions.json`.
  Private-introspection, supported-interpreter and future-API limits remain
  explicit. Do not relabel this as every mutation killed or universal equivalence.
- `continue-remediation-review.md`, `continue-endpoint-alias-review.md` and
  `continue-empty-vector-equivalence.md` retain scoped reviews. The former
  endpoint/count uncertainty is resolved for the stated public paths; do not
  repeat those investigations or add private-state snapshots.
- `continue-analysis-final.json/log`: native Lizard 1,518 functions, maximum 20,
  weighted mean 3.4130; four original discovery errors and cognitive UNKNOWN
  still force exit 2. Reviewed Bandit warnings remain visible. Strict docs,
  whole-source Ruff/format/ty and final actual backlog audit passed.

Fresh external artifacts and wheel-only Python 3.12.15 smoke passed, including
installed collection-error controls. Verified retained locations:
`C:/Users/Jeff/AppData/Local/Temp/fdau-alignment-current-a5e76508335f444f98063a3ddb99dc86/dist`
and sibling `installed`. Digests are in the current JSON receipt and ledger.
These paths and ignored reports are local-only; preserve them before eventual
worktree retirement. Older dated gates are not substitutes for current proof.

### Remaining boundaries and restart rules

Tasks 4/7 and STRICT acceptance remain incomplete: the shared cognitive library
is still unavailable (Jeff reconfirmed), native Lizard has four discovery
omissions, network audit proof remains timed out, and exact-commit remote CI is
unobserved. Do not retry unchanged network timeouts, rewrite sound source for
Lizard, substitute a cognitive analyzer or claim acceptance from routine tests.

All project Python execution goes through locked all-groups uv in this feature
directory. External wheel-only checks use explicitly selected uv environments
with `--no-project` to prevent editable fallback. Cache-lock denial requires
narrow sandbox escalation; never use python/py/venv executables directly.
The shared Git hook is a corrected uv-only launcher pointing to this feature
environment; retain it and the worktree until verified main reinstallation.

Main's three preserved files were compared and copied to local
`integration-main-originals/` under this execution workspace. The design matches
feature byte-for-byte; the executable-steps document differs only in recorded
progress/status, scratch path and approval note; main HANDOFF is an older pointer.
Main remains dirty. Do not discard its files, remove a dirty worktree, silently
merge over them or touch the unrelated worktree. A future local integration must
preserve these originals, reconcile current authority, verify main, retain uv-only
hooks, and preserve ignored evidence before cleanup.

This request ends the session with **handoff text only**. No implementation,
integration, remote operation or plugin/version update follows it in this session.

## Task 4 resumed checkpoint — 2026-10-25

The restart below was followed in the existing feature worktree. The retained
twelve tooling/test edits were preserved, and remediation proceeded in bounded
groups. See the [current evidence](docs/reviews/2026-10-25-strict-heavy-starter-adoption.md#resumed-task-4-remediation-checkpoint)
and the existing ignored plan ledger for exact commands and raw results.

Current result: 23 additional inherited mutation survivors are killed by native
differential controls; 95 have individually mapped, bounded equivalence reviews;
two endpoint-alias questions and collection-count error taxonomy remain open.
All 22 retained Bandit findings have scoped dispositions, including two retained
trust advisories. No runtime library source changed. Current focused contract
verification passed 76 tests; focused analysis/mutation checks passed 20, and
whole-source Ruff/format/ty passed. Mandatory installed hooks supply the final
checkpoint save gate; check `task4-resume-commit.log`, the ledger and Git history
for its observed result. The first `task4-resume-commit.log` attempt was stopped:
the inherited native hook launcher invoked the venv interpreter directly. Its
preserved original and corrected uv-only launcher are local state, and only
`task4-resume-commit-uv.log` can establish the compliant save. Earlier 644-test
evidence is historical.

Interactive Python commands and native mutation test children used locked
all-groups uv. The inherited hook-launcher violation above was corrected before
the save retry. Preserve its uv-only launch when reinstalling from verified main;
the default generated pre-commit launcher uses a direct interpreter. Five subprocess test modules and mutation/audit
composition were reconciled accordingly. Existing provenance tests are now in
the selected mutation suite. The external dependency matrix still constructs
direct interpreter commands: reconcile it before invoking it under the current
all-Python-through-uv instruction. No network audit or full mutation batch was
rerun. Native installed-source inspection passed; no new discovery claim follows.

Next bounded action: reconcile general collection-limit error taxonomy against
the canonical specification and completed C1.3 plan, including existing inline
and allow-list count assertions, before changing runtime behavior or freezing an
error priority. Retain endpoint-alias uncertainty unless a meaningful public
control or bounded equivalence argument resolves it. Do not repeat the completed
Unicode/exact-type/payload groups or the 22-finding security review.

Task 4/7 and STRICT acceptance remain incomplete. Cognitive extraction, four
Lizard discovery omissions, timed-out network proof and exact-commit CI remain
open. Main/unrelated worktrees remain untouched; no integration, push or release
is authorized. Verify current feature HEAD and cleanliness because saving this
checkpoint creates a later commit than the restart's `ea50bf0`.

## Restart point — 2026-10-25 22:15 UTC, failed resume corrected

Jeff requested this refreshed handoff after stopping a failed resume. **Start
from the existing work, not from a new implementation or template migration.**
The Task 4 resume point and retained evidence below remain applicable. STRICT
acceptance is incomplete; no plan task was completed in the failed resume.

### What happened and what was verified

- The agent incorrectly told Jeff to open the feature worktree in another
  session because the advertised skills came from main. Jeff had already
  started a fresh session and explicitly directed the agent to manage the
  worktree and source mismatch itself. That instruction is binding.
- The agent then bypassed uv's cache-lock permission failure by invoking
  `.venv/Scripts/python.exe` directly. Jeff explicitly restated that **ALL
  Python execution must go through uv**. The direct runs are workflow
  violations and must not be used as onboarding acceptance evidence.
- A subsequent authorized `uv run --locked --all-groups python
  .codex/skills/backlog-status/scripts/backlog_status.py audit` exited 0,
  with no findings. Its local log is
  `.superpowers/sdd/2026-10-25-strict-heavy-starter-onboarding/resume-uv-audit.log`.
  Handoff closeout reran both `audit` and `next` through that same uv prefix;
  both exited 0 with no findings. Their local logs are
  `restart-handoff-uv-audit.log` and `restart-handoff-uv-next.log` in the same
  directory. Both recommend `write_plan C1.4`; this does not displace the
  authorized crosscutting onboarding work or select C1.4. Earlier direct
  runs do not supply acceptance evidence.
- Native plugin listings from the feature directory showed the selected
  SP 7.0.0 and gz-skills 0.8.0 installed/enabled, Backplane disabled and the
  legacy gz-skills source disabled. Actual cached Git HEADs matched the
  bundle pins. Reading these installed sources is possible here. This is
  installation/provenance evidence; it does not re-prove fresh discovery.
  Verified installed skill roots are
  `C:/Users/Jeff/.codex/plugins/cache/skills-first-starter/superpowers/7.0.0/skills`
  and `C:/Users/Jeff/.codex/plugins/cache/skills-first-starter/gz-skills/0.8.0/skills`.
- Feature HEAD remains `ea50bf03824dd37ceaacfbc21dcf7f4d87ae7b28`; main
  remains `3a5211bfe3c1ab80e25758fce61356dd6ef7cbef`. The twelve existing
  tooling/test edits remain uncommitted. No implementation edits, commits,
  merges, pushes or dependency changes occurred in the failed resume.
- A read-only Bandit reviewer was interrupted when Jeff stopped execution.
  It produced preliminary observations, no completed review artifact or
  accepted disposition. All 22 findings remain open. No reviewer is running.
- The ledger, round-2 mutation results, raw Bandit report, prior 644-test
  quality log, prior native-discovery result and both external artifact/test
  directories named below were checked present at this checkpoint.
  Their earlier results are dated evidence, not new candidate verification.

### Required approach for the restart

1. **Own the workspace.** Set every project command's working directory to
   `U:/repos/xp/xplane-fdau/.worktrees/strict-heavy-onboarding`. Verify its
   branch, HEAD and diff. Jeff need not open, switch, create or repair a
   worktree for the agent. Preserve main's original design/plan edits and
   the unrelated dependency-refresh worktree.
2. **Enter once, deliberately.** Read this handoff, the applicable feature
   instructions and required authorities, then the approved onboarding
   design/plan and existing ledger. Read long authorities in bounded parts
   so output truncation cannot masquerade as a completed read. Load the
   selected native skills and project adapters; never silently substitute
   main's legacy skill versions. Diagnose a source mismatch using native
   observations and installed-source provenance, preserving user defaults
   and managed caches. Ask only for a specific unresolved required action,
   after exhausting authorized ways to resolve it here.
3. **Use uv for every Python execution.** This includes inspection snippets,
   scratch scripts, tests and verification. Use the exact locked/all-groups
   environment required by the feature policy. If uv cannot access its
   configured cache, request the tool's narrowly scoped sandbox escalation;
   the uv audit above succeeded that way. Never fall back to `python`,
   `py`, a venv executable, or an unreviewed alternate environment. Check
   existing direct-interpreter tooling against this instruction before
   using it; do not invent an exemption. Use PowerShell for simple file/Git
   inspection. Unsupported CLI flags are not evidence: audit/next do not
   accept `--json`.
4. **Bound the work.** Jeff objected that template alignment had grown into
   an oversized implementation slice. Resume only Task 4's retained
   remediation: one reviewable survivor group or security finding at a
   time, with ledgered result and next action. Do not repeat completed
   Tasks 1–3/5–6, refresh templates/tools, start C1.4, or broaden the weak-test
   audit. A context window ending is not itself a technical defect; avoid
   making successors reconstruct repeated exploration or unfinished claims.
5. **Prove the behavior.** Follow the approved tests-first workflow for
   actual corrections. Derive expected behavior from the governing
   contract, demonstrate a realistic negative control, then verify the
   correction. Preserve existing edits. Do not add private-signature,
   prose or temporary-state snapshots merely to kill mutations. Keep raw
   mutation results and individual survivor dispositions linked.
6. **Keep proof precise.** Run focused unittest/Ruff/ty during remediation.
   Run the required stable-candidate gate at closeout; installed commit
   hooks are mandatory. Do not repeat multi-minute complete gates without
   a changed candidate or unresolved reason. Scope reviews explicitly;
   interrupted reviews and passing tests do not establish security or
   STRICT acceptance. Keep commentary brief and candid about findings.
7. **Separate external dependencies from local work.** Cognitive extraction,
   the four Lizard omissions, timed-out pip-audit proof and exact-commit CI
   remain open as described below. Finish independent authorized work,
   preserve UNKNOWN/FAIL, and report the exact prerequisite. Do not invent
   analyzers, change thresholds, retry unchanged timeouts, or claim whole
   onboarding completion to close a checkpoint.
8. **Finish the temporary branch deliberately.** After required work and
   review are ready, present a concrete result for the separate integration
   decision. If Jeff selects local integration, follow exact-fast-forward
   main verification, reinstall hooks from verified main, then remove the
   temporary worktree/branch through Git. Do not remove this dirty worktree
   or leave it as a permanent delivery path. Merge, push and release authority
   remain separate; this handoff request authorizes none of them.

**First implementation step after entry:** inspect the retained round-2
survivors and the Unicode boundary/error-precedence requirements identified
below. Complete one bounded group with focused evidence before moving on.
This refreshed handoff ends the failed session; it does not authorize further
implementation before the next resume. Only handoff text and ignored resume
diagnostics were changed for continuity. No new acceptance claim is made.

## Resume point — 2026-10-25, strict heavy onboarding / Task 4

Observed **2026-10-25 21:36 UTC**. Jeff requested a handoff because context was
nearly full after a long execution session. This section supersedes older resume
points below. Work is preserved locally; **STRICT acceptance is incomplete**.

Use this retained worktree as the working directory:
`U:/repos/xp/xplane-fdau/.worktrees/strict-heavy-onboarding`.
Branch: `chore/strict-heavy-onboarding`.
HEAD: `ea50bf03824dd37ceaacfbc21dcf7f4d87ae7b28`
(`build: adopt strict heavy starter tooling and policy`). Main remains at
`3a5211bfe3c1ab80e25758fce61356dd6ef7cbef`; it has not been integrated or pushed.
Main's pre-existing approved spec/plan edits are preserved. The unrelated
`chore/dependency-refresh-2026-10-18` worktree remains untouched.

**First action:** read session authorities, the
[approved plan](docs/superpowers/plans/2026-10-25-strict-heavy-starter-onboarding.md),
[design](docs/superpowers/specs/2026-10-11-skills-first-native-adoption-design.md),
and [evidence](docs/reviews/2026-10-25-strict-heavy-starter-adoption.md); compare
HEAD and `git diff`, then run backlog audit/next. Stop on findings. Expected next
product action is `write_plan C1.4`, but do not select it: the active authorized
work is onboarding Task 4 remediation, followed by Task 7 acceptance.
C1.3 is already verified at 4/4 gates. Do not reopen it or repeat Tasks 1–3/5–6.

### Settled decisions and committed work

- Jeff approved strict heavy adoption; Backplane stays disabled and FDAU delivery
  authority stays local. No gzkit lifecycle or runtime feature is introduced.
- Selected starter v0.6.0/full SHA and shared SP 7.0.0/gz-skills 0.8.0 pins are
  recorded in `.skills-first/bundle.lock.json`. Exact environment: managed
  Python 3.12.15, uv/uv_build 0.13.5, Ruff 0.17.2 (`py312`), ty 0.0.91 (`3.12`).
- Native installation, restored user defaults, outside-project control and fresh
  selected-source discovery passed in the earlier execution. The agent owns
  resuming in the feature worktree and reconciling its selected sources;
  main intentionally retains its old configuration until verified integration.
- Foundation offline hygiene passed. Its separate coverage run passed 630 tests:
  95.08% statements, 91.75% branches, 94.18% combined. External wheel-only exact
  Python smoke and real valid/invalid typing consumers passed. The source-independent
  build explicitly built the wheel from the sdist. These are foundation observations,
  not a claim that all later acceptance work is finished.
- Native pre-commit runs four checks, including full unittest. No hook was bypassed.
  Its shared launcher points to this feature environment: retain the worktree and
  reinstall from verified main before eventual removal. Main's old junction and
  its target are rollback state, not deletion targets.

### Uncommitted remediation, already verified

Twelve code/test files remain modified: backlog `adherence.py`, `edit.py`,
`lifecycle.py`, `rules.py`; hygiene's script; `tools/runtime_imports.py`; and
`test_backlog_status_edit`, `test_backlog_status_lifecycle`, `test_release_tool`,
`test_canonical_json`, `test_contract_identity`, `test_contract_values`.
They separate existing validation/fixture responsibilities and add missing tests
for existing public contracts. **No runtime library implementation changed in
this checkpoint.** Do not discard or reimplement this diff.

The final existing-source aggregate passed **644 unittest tests in 405.539 seconds**,
Ruff check/format and ty. Focused backlog checks passed 107 tests; related
archive/hygiene/rules/import checks passed 45. Ruff C901 has no findings and
native Lizard has no discovered function/module/project limit violations under
20/10/5. Its original four discovery errors remain errors. Independent review
of this remediation retained no new Critical/Important/Minor defects; it ran no
tests and did not certify STRICT acceptance. A formatting-only annotation wrap
was corrected before the passing final aggregate.

The selected mutation baseline now passes 62 tests. Original native batch:
1,436 cases = 1,199 killed, 236 survivors, one encoding-incompetent case.
That encoding case was reproduced, fixed in the test bootstrap, and rerun
natively as normal/killed. Differential reruns killed 97, then another 18 of the
original survivors; **121 remain under review**. These are incremental controls,
not a newly executed complete batch. Runtime source hashes remained unchanged.
Do not relabel the retained batch as a fresh passing mutation measurement.

### Exact remaining work

1. Resume survivor review from the raw round-2 results. Three likely next
   regressions were identified but **not added**: valid Unicode scalars U+D7FF
   and U+E000 adjacent to the surrogate range. Add positive direct-text/parameter
   cases and rerun the corresponding surviving boundary mutations. Also assess
   the array-count check moved from phase 2 to phase 1 against the approved
   deterministic error-order contract (design around line 1413); do not invent
   a new error priority merely to kill a mutation.
2. Disposition every remaining meaningful survivor. Several concern private
   signatures, deferred private annotations, closed vocabularies, Enum/Boolean
   identities, literal identities, redundant guards or repeated pure phases.
   Do not declare all harmless without checking reachable public behavior.
   CPython 3.12.15's `Objects/unicodeobject.c` was inspected for Latin-1 iteration
   caching; that evidence does not establish arbitrary string-identity equivalence.
3. Review the 22 retained Bandit findings in context: 11 B404, eight B603, one
   B607, one B105 path-string false-positive candidate, one medium B310 opener
   advisory. There were no analyzer errors. Subprocess argument vectors/ownership
   and the bounded fixed-origin PyPI caller checks were inspected, but no clean
   security measurement was declared. Preserve raw findings; no blanket suppression,
   scope narrowing or threshold workaround was applied.
4. Update the existing evidence/plan after dispositions, verify affected changes,
   and save the remediation through normal installed hooks. It is intentionally
   **uncommitted** at this handoff. Final measurements must track affected inputs.

**External/open acceptance:** cognitive UNKNOWN until Jeff/upstream extracts the
shared library from gzkit and integrates its contract into the starter. The old
library was a bust: no complexipy substitute, copied gzkit code, local analyzer,
or invented equivalent threshold. Lizard 1.24.3 omits inline definitions in
`formats/xplane_fdr/config.py`, `reader.py`, `sinks/xplane_fdr.py`, and the identity
test Protocol; do not rewrite sound code for that parser. Two native pip-audit
attempts timed out at 600 seconds; bounded Windows tree cleanup is corrected and
proved, but network proof is UNKNOWN. Do not retry without a relevant change.
Exact-commit remote CI is UNKNOWN; Git sync, main integration and releases retain
separate authorization gates. No release is authorized. The broader weak-test
audit is still open.

### Local evidence and continuity

All execution evidence is local-only under
`.superpowers/sdd/2026-10-25-strict-heavy-starter-onboarding/`:
`progress.md` records completed Tasks 1–3/5–6 and the still-open Task 4;
`task4-remediation-quality-retry.log` proves the 644-test aggregate;
`task4-backlog-all-focused.log` and `task4-tooling-fixtures-focused.log` hold the
focused checks. `task4-survivor-rerun.jsonl` and `task4-survivor-round2.jsonl`
retain work IDs/diffs/results; their summary JSON files prove 97/18 additional
kills. `task4-bandit-current.json`, `review.md` and
`review-remediation.md` preserve analysis/review context. Foundation evidence is
`task7-offline-hygiene.log`, `task7-coverage.json`,
`task7-native-fresh-result.json`, and `task7-installed-typing.json`.

Retained external artifacts:
`C:/Users/Jeff/AppData/Local/Temp/fdau-strict-artifacts-93a10c233f364f4da2cd32a1aac741e7`.
Installed test environment:
`C:/Users/Jeff/AppData/Local/Temp/fdau-strict-wheel-a715d8a733a047aba95a5a7795e6fe7f`.
They were checked present at handoff; recheck before reuse. Detailed hashes and
provenance are in the dated review. Preserve the ignored ledger while work is
open. No verification process remains intentionally running.

Standing authorization covers the approved onboarding plan and necessary
tooling/test remediation; it survives the handoff. It does not grant a merge,
push, publication, Backplane activation or cognitive-library implementation.
Use the project adapters, `superpowers:executing-plans`, TDD/verification and
the selected gz-skills review/quality workflows; do not restart planning.

## Historical checkpoint — 2026-10-04, C1.3 draft review and test-quality concern

Observed 2026-10-05 01:02 UTC before this checkpoint: `main` at
`e56e6a9de3ba961315f2d60d5ba22c5daca1ddc0`, with only the primary worktree.
The fetched remote and final save-point state must be rechecked on return.

**Current objective:** Preserve the unapproved
[C1.3 draft plan](docs/superpowers/plans/2026-10-04-c1-3-typed-values-payload-references.md)
and the unresolved test-quality/workflow reliability concern. C1.3 remains
`specified`, unselected, at 0/4 gates. No C1.3 implementation or plan approval
occurred. C1.2 remains verified and locally integrated as recorded below.

**Latest result and correction:** Review initially treated the assertions in
`tests/test_backlog_governance.py:977` requiring C1.3 to remain draft, without
approval or completion evidence, as a plan-maintenance obligation. Jeff
challenged that recommendation. The agent withdrew it: those assertions freeze
temporary state rather than test approval/evidence rules. They remain in the
checkpoint's existing draft-related test edits; they are unresolved, not an
accepted enduring test requirement. The draft's self-review PASS does not close
this finding or grant execution authority.

The durable [test-quality audit](docs/reviews/2026-10-04-test-quality-audit.json)
inventories 581 methods in 41 test modules and identifies a conservative lower
bound of 19 additional weak methods: ten documentation wording/metadata checks,
six skill-guidance phrase checks, and three delivery-state/handoff snapshots.
It lists exact locations, correction shapes, other candidates, and exclusions.
This was static screening with candidate inspection, not an exhaustive mutation
audit or certification of unflagged tests. Two in-memory demonstrations showed
a keyword-only document passing an explanatory-documentation check and approved
C1.3 metadata failing the draft snapshot. Neither modified repository files.

**User concern:** Jeff questioned how repeated Superpowers use can coexist with
these failures. Current `writing-good-tests.md` explicitly prohibits change
detectors and replacing behavior checks with text presence. Older plans
prescribed some of the offending assertions; later implementation and review
preserved the pattern. The agent acknowledged that procedural checkpoints did
not enforce substantive test quality here. No upstream skill defect, historical
skill-version explanation, or approved workflow redesign was established.
Do not treat another declaration of skill compliance or a passing suite as
resolution. Trace proposed tests to requirements, observable failure, a realistic
defect they detect, and legitimate changes they must allow.

**First permissible action on return:** Read project authorities and run backlog
`audit`/`next`, then address the test-quality finding with Jeff before treating
the C1.3 draft as ready for execution. Inspect the audit's cited assertions and
distinguish stable contracts from temporary-state or prose snapshots. A corrected
test must exercise the consuming behavior; deleting every governance test is
not the proposed correction. Test remediation and any workflow change still
need their appropriate authorized scope. C1.3 selection and implementation
require explicit plan approval. Stop on audit findings or changed authority.

**Verification and local state:** Checkpoint verification passed 63 focused
documentation/governance/public-API/project-skill tests, strict MkDocs build,
the documentation coverage gate (41.6% against 40%), focused Ruff lint/format,
and ty. Backlog audit/next found no findings and recommend `write_plan C1.3`.
The project-skill tests emit intentional failure messages from injected runners;
they did not execute a real full hygiene gate. The complete quality/hygiene
gate was not required for this documentation/governance-only save point.
Explicit checkpoint hooks passed Ruff lint/format and detect-secrets after
removing optional source-file checksum fields from the audit report. Those
generated hashes were verified false positives; the secret baseline was not
changed. The initial checkpoint excluded the pre-existing `uv.lock` changes.
Jeff subsequently requested that they also be handled and synced. Their origin
remains unestablished, but their contents were reviewed and validated unchanged:
lock revision 3 to 5, ten development/transitive version updates, no packages
added or removed, and one new `virtualenv` dependency edge to the already-locked
`packaging` package. Runtime dependencies remain empty. Offline lock check and
frozen sync passed with uv 0.12.23 and Python 3.12.15. The complete offline hygiene
gate passed all 581 tests with 95% coverage, code/documentation/backlog checks,
and fresh wheel/sdist metadata and inventory checks. This validates the retained
lock update; it does not resolve the test-quality findings above or establish a
complete dependency refresh. The follow-up save point includes `uv.lock` and
this handoff update. Recheck its final Git state on return. The temporary audit
copy under Jeff's system temp directory is
local-only; the linked repository copy is the durable report.

**Authorization:** Jeff explicitly requested this handoff and ordinary Git sync.
He also explicitly requested handling the remaining lockfile. That authorizes
its reviewed, verified follow-up commit/push, not test remediation completion,
C1.3 implementation, dependency refresh, tags, publication, release, or edits
to another repository. Release gate G1 remains waiting.

## Prior resume point — 2026-10-04, after C1.2 local integration

Observed 2026-10-05 00:01 UTC, before this handoff and requested ordinary Git
sync: `main` was clean at `c7785870e74c16966794352527fb6a28b8a4fa17`,
15 commits ahead of the freshly fetched `origin/main`, with no remote
divergence. Only the main worktree exists. Recheck Git on return because this
handoff's sync creates a later commit.

**Current objective:** C1.2 identity, hashing, references, authority, and
provenance is complete, `verified` at 4/4 gates, and integrated into `main`.
Its [completed plan](docs/superpowers/plans/2026-10-04-c1-2-identity-hashing-references-provenance.md),
[completion record](.superpowers/sdd/2026-10-04-c1-2-identity-hashing-references-provenance/completion.md),
and [review disposition](.superpowers/sdd/2026-10-04-c1-2-identity-hashing-references-provenance/review.md)
are durable evidence. The completed selection was cleared through the guarded
backlog adapter; no child is selected. The resulting audit has no findings and
reports `action=write_plan child=C1.3`. C1.3 typed values and content-addressed
payload references remains `specified`, at 0/4 gates, with no plan.

**Latest result:** The independent whole-branch review identified five
Important findings; all were reproduced and resolved with regression tests.
The final complete offline hygiene gate passed 581 `unittest` tests with 95%
coverage on Python 3.12.14, strict documentation and code checks, and fresh
wheel/sdist metadata and inventory checks. After the user chose local
integration, main fast-forwarded to the exact reviewed branch HEAD. Frozen
offline sync, lock check, backlog audit, two live-state tests, a fresh external
artifact pair, and external installed-wheel smoke all passed on main. Its
artifact hashes match the branch gate. The temporary feature worktree and
branch were then removed. The complete gate was not repeated on the identical
merged tree, following the repository's exact fast-forward verification rule.

**Local-only evidence:** The verified main artifact pair and isolated Python
3.12.14 environment remain at
`C:\Users\Jeff\AppData\Local\Temp\xplane-fdau-merge-8cc468f4616f4b34910d0a58a8198793`.
Its `main-verification.json` records the main HEAD and artifact digests. The
ignored receipt at
`.superpowers/sdd/2026-10-04-c1-2-identity-hashing-references-provenance/local-integration.json`
adds focused main-check results. These paths were verified locally and are
not available from a fresh clone; the tracked completion and gate receipts
remain the portable evidence. The completion record's pending-integration
sentence describes its earlier observation and is superseded by this handoff.

**First permissible action on return:** Read `AGENTS.md` and its linked
authorities, then run backlog `audit` and `next`. Use
`superpowers:writing-plans` to draft one reviewable C1.3 implementation plan
under the approved
[canonical-contract design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md).
Expected result: exact files, test-first `unittest` steps, verification commands,
and commit boundaries for C1.3. Obtain plan approval before selecting C1.3 or
implementing it. Stop on an audit finding, changed authority, or missing
approval.

**Decisions and boundaries:** The user approved native implementation followed
by one independent whole-branch review, selected local integration, and then
explicitly requested this handoff and ordinary Git sync. These approvals cover
the completed C1.2 work and its save point. Later model factories, public model
hash dispatch, family loaders, schemas, and corpus resources retain their
approved later-child ownership. Python 3.12 is the sole supported minor;
runtime remains pure Python and standard-library-only. Release gate `G1`
remains waiting, with tags and publication separately gated.

## Prior resume point — 2026-09-28, Python tooling survey

Observed 2026-09-28 00:45 UTC, before this handoff and requested ordinary Git
sync: `main` was clean at `d1d1cadf778e2f614a877fa13c5d124af97a137e`
and matched `origin/main`; only the main worktree existed. Recheck Git state on
return because this handoff's sync will create a later commit.

**Current objective:** `C1.2` identity, hashing, references, authority, and
provenance is `specified`, dependency-ready, and at 0/4 gates with no plan. No
child is selected. Its approved
[canonical-contract design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md)
governs planning; `BACKLOG.md` owns current delivery state. `C1.1` is verified
at 4/4 gates with accepted review; see its
[completed plan](docs/superpowers/plans/2026-09-27-c1-1-canonical-json-number-encoding.md)
and [completion evidence](.superpowers/sdd/2026-09-27-c1-1-canonical-json-number-encoding/completion.md).

**Latest result:** This checkout's uv-managed `.venv` now uses CPython 3.12.14
through ordinary `uv run python`; `.python-version` intentionally selects the
3.12 minor line and `pyproject.toml` requires `>=3.12,<3.13`. The complete
quality gate passed 554 `unittest` tests with 94% coverage on 3.12.14. A fresh
external wheel/sdist passed strict metadata and inventory checks, and the wheel
passed installed smoke in a separate uv-managed 3.12.14 environment. The
temporary artifact directory was removed on success. No tracked file changed
for the interpreter switch, and no Python-version Git commit was needed.

**Cross-project survey:** Five of the ten local repositories under the sibling
`xp` directory have Python manifests. `q4xpcc` is the direct XPPython3 plugin;
this repository is the future canonical core. XPPython3 4.x includes its own
private Python 3.12 runtime, independent of uv's local development interpreter
([upstream documentation](https://xppython3.readthedocs.io/en/latest/)).
`xplane-webapi` supplies a separate Web API client consumed by q4xpcc's local
supervisor; Ortho4XP is a scenery generator; xpcl is an NNG/PySide6 telemetry
client. Read-only file and existing-environment observations:

| Repository | `.python-version` | `requires-python` | Existing `.venv` |
| --- | --- | --- | --- |
| `q4xpcc` | `3.12.13` | `==3.12.*` | 3.12.14 |
| `xplane-fdau` | `3.12` | `>=3.12,<3.13` | 3.12.14 |
| `xplane-webapi` | `3.13` | `>=3.12,<3.14` | 3.13.14 |
| `Ortho4XP` | `3.13.14` | `>=3.13,<3.14` | 3.13.15 |
| `xpcl` | absent | `>=3.9` | 3.13.14 |

The exact local selectors for q4xpcc and Ortho4XP trail their observed
interpreters; their `pyproject.toml` ranges admit those patches. No sibling
repository was edited. `xplane-webapi` already had a modified `BACKLOG.md`
when inspected; preserve that unrelated work. All observations above are
local-only and must be rechecked before a cross-repository change.

**First permissible action on return:** Read `AGENTS.md` and its linked
authorities; run backlog `audit` and `next`. Use `superpowers:writing-plans` to
draft one reviewable C1.2 implementation plan from the approved design. Obtain
plan approval before selecting C1.2 or implementing it. If the next request is
to align other repositories' exact Python selectors, inspect each repository's
own instructions and state first; this handoff grants no cross-repository edit
authority. Stop on an audit finding or changed authority. Release gate `G1`
remains waiting; no tag or publication was authorized.

## Prior resume point — 2026-09-27, after C1.1

Observed 2026-09-27 23:28 UTC, before this handoff and Git-sync commit: `main`
was clean at `93a04156d460e920e2711ae97e514ca53f6bac3b`, one commit ahead
of `origin/main`. Only the main worktree existed. Recheck Git and backlog state
on return because the requested ordinary sync will create a later commit.

**Current objective:** `C1.2` identity, hashing, references, authority, and
provenance is the first dependency-ready local child. It is `specified`, has
0/4 delivery gates, and has no implementation plan. The governing
[canonical-contract design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md)
is approved. `BACKLOG.md` remains the delivery-state authority; no child is
currently selected.

**Latest result:** `C1.1` canonical JSON and binary64/integer encoding is
`verified` with 4/4 gates and accepted independent review. Its
[completed plan](docs/superpowers/plans/2026-09-27-c1-1-canonical-json-number-encoding.md),
[completion record](.superpowers/sdd/2026-09-27-c1-1-canonical-json-number-encoding/completion.md),
and [review](.superpowers/sdd/2026-09-27-c1-1-canonical-json-number-encoding/review.md)
are committed. The completed C1.1 selection was cleared in `93a0415`; this
local commit is the one pending sync at observation time. Strict backlog
`audit` and `next` on 2026-09-27 found no findings and recommended
`action=write_plan child=C1.2`.

**First permissible action on return:** Read `AGENTS.md` and its linked
authorities; run backlog `audit` and `next`. Use
`superpowers:writing-plans` to create a single-child C1.2 implementation plan
from the approved design. Expected result: a reviewable plan with exact files,
test-first steps, verification, and commit boundaries. Obtain plan approval
before selecting C1.2 or starting implementation. Stop on an audit finding,
changed authority, or missing approval.

**Maintenance and boundaries:** The explicit 2026-09-27 dependency refresh
passed its guarded apply, focused `unittest`, full offline hygiene, and external
Python 3.12 source and installed-wheel checks. `uv lock --upgrade` changed no
tracked files. Four older transitive packages remain explained by Wily/Radon
version constraints. The project supports only Python 3.12
(`>=3.12,<3.13`); the local virtual environment uses 3.12.13. The installed
`gz-skills@gz-skills` plugin remains verified at the project pin v0.5.0.
Temporary refresh artifacts under the system temp directory are local-only.
No tag, package publication, GitHub release, or q4xpcc edit was authorized.
Release gate `G1` remains waiting.

## Prior resume point — 2026-09-27, before C1.1

Observed 2026-09-27 20:58 UTC, before this handoff commit: `main` was clean at
`b6f55eb92ede85df07fe8125d0cd419d00ae59ac` and matched `origin/main`.
`git worktree list` showed only the `main` checkout; no C1.1 feature branch or
worktree exists. Recheck Git state on return because this handoff's Git sync
will create a later commit.

**Current objective:** C1.1 canonical JSON and number encoding. Its approved
[cross-epic design](docs/superpowers/specs/2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md)
has a reviewed but still
[draft implementation plan](docs/superpowers/plans/2026-09-27-c1-1-canonical-json-number-encoding.md).
`BACKLOG.md` remains authoritative: C1.1 is `specified`, has 0/4 gates, and
has not entered implementation. No C1.1 runtime code or delivery evidence was
created by the planning reviews or Git sync.

**Last completed action:** The Python 3.12-only compatibility and dependency/
tooling maintenance, together with the C1.1 draft plan, was committed as
`b6f55eb` and synced to `origin/main`. Full offline hygiene passed with 94%
coverage; a fresh wheel/sdist passed strict metadata and exact-inventory
checks, and an external Python 3.12.13 installed-wheel smoke passed. Its
temporary artifact directory is local-only:
`C:\Users\Jeff\AppData\Local\Temp\xplane-fdau-sync-5254e7536f78456abfe6153ccc766e17`.
No tag, package publication, GitHub release, or q4xpcc edit occurred.

**First permissible action on return:** Read `AGENTS.md` and its linked
authorities; run backlog `audit` and `next`. Obtain Jeff's explicit approval
of the C1.1 plan before selecting the child or starting Task 1. With that
approval and a clean current `main`, use `superpowers:using-git-worktrees` to
create the temporary C1.1 branch/worktree from the verified HEAD, then follow
the plan's guarded lifecycle and test-first execution steps. Stop on an audit
finding, changed baseline, or missing approval; this handoff and ordinary Git
sync do not themselves authorize implementation or release.

## Prior resume point — 2026-09-20

2026-09-27 maintenance update: support the Python 3.12 minor line only for
now, matching XPPython3's embedded interpreter. The dependency refresh includes
the reviewed gz-skills v0.5.0 project pin and ignored Superpowers checkout
v6.4.2. Direct full offline hygiene passed. The guarded refresh also exited
successfully after its external Python 3.12 source tests and installed-wheel
smoke. Four older transitive packages remain constrained by Wily/Radon; no
release or Git sync was performed.

**Current objective:** `B1.1` source-layout migration is verified with 5/5
gates and accepted independent review, and was locally integrated into `main`
at `1f66a0f`. The temporary worktree and branch were removed. The project
reviewed and adopted `gz-skills` v0.4.0 before implementation; the project pin
has since advanced to reviewed v0.5.0. `T2.2` remains
verified. `C1.1` is the next canonical local child.

**Exact next action on return:** Read AGENTS.md and the linked authorities,
then run the backlog audit and next commands. The reported action is to write
an approved single-child `C1.1` implementation plan from its approved
canonical-contract design.

## Observed state and evidence

- B1.1's 17 runtime files moved byte-for-byte to `src/xplane_fdau`; the
  flat package root is gone. The completed plan and five gate receipts are
  under `docs/superpowers/plans/2026-08-09-src-layout-migration.md` and
  `.superpowers/sdd/2026-08-09-src-layout-migration/`. Full offline hygiene
  passed 521 `unittest` tests, 43.9% coverage, strict docs, and exact wheel/sdist
  checks. External Python 3.12.13 installed-wheel smoke passed. The merged
  `main` checkout passed full offline hygiene: 521 tests in 292.904 seconds,
  43.9% coverage, strict docs, pre-commit, and exact artifacts. The old flat
  checkout held only ignored Python bytecode after merge; its verified cache
  tree was removed before the final green gate. No release or Git push occurred.
- T2.2 was integrated into `main` at commit `431c195`. Its verified backlog
  state and evidence remain unchanged by the local quality-cadence correction.
- The approved plan is
  `docs/superpowers/plans/2026-09-19-t2-2-dependency-toolchain-refresh.md`.
  Completion, review, and four gate records are under
  `.superpowers/sdd/2026-09-19-t2-2-dependency-toolchain-refresh/`.
- T2.2 originally pinned uv 0.12.17; the 2026-09-27 tooling-policy correction
  retains a supported minimum so newer uv releases can run. The adapter inventories 98 registry packages and records
  five constrained package versions with their upstream owners. It reported no
  yanks, advisories, or blockers. Runtime remains pure Python and
  standard-library-only.
- One wheel/sdist pair passed exact inventory checks. CPython 3.12, 3.13,
  and 3.14 each passed 511 source `unittest` tests and an installed-wheel
  smoke test. The final active-Python quality gate passed 516 tests and 43.9%
  coverage against a 40% minimum. Review accepted the implementation with no
  remaining Critical or Important findings. A minor matrix subprocess-timeout
  concern is recorded in `review.md`.
- The installed and enabled `gz-skills@gz-skills` plugin was verified at
  version 0.5.0 from the pinned official Git marketplace. The original v0.4.0
  adoption evidence is in
  `.superpowers/sdd/2026-09-20-gz-skills-v0-4-0/review.md`. T2.2's Python/uv
  adapter does not mutate the plugin cache.
- The ignored Superpowers checkout was fast-forwarded from v6.3.0 to upstream
  v6.4.2 for the 2026-09-27 dependency refresh.

## Fast local closeout follow-up

Jeff approved a limited correction after B1.1's repeated multi-minute gates:
move existing static, security, docs, hook, and live-state checks ahead of
coverage; keep one complete branch gate; and use documented focused checks
after an exact local fast-forward. The implementation uses existing commands
and adds no merge verifier. Independent review found no code defect; its plan
checklist finding was corrected. The single full offline hygiene gate passed
on branch commit `af2bfc2`, with 94% coverage and an exact wheel/sdist pair.
Jeff selected local integration. Main fast-forwarded to `ed10665`; frozen
sync, lock, strict backlog audit, both live-state tests, and one fresh external
wheel/sdist pair passed on that exact commit. The temporary worktree and branch
were removed. No Git push or release action occurred. The approved design and
plan are under
`docs/superpowers/specs/2026-09-20-fast-local-closeout-design.md` and
`docs/superpowers/plans/2026-09-20-fast-local-closeout.md`. C1.1 remains
the next canonical child planning action after this maintenance correction.

## Quality-control follow-up

Jeff flagged the repeated multi-minute full gates during B1.1 as too costly
for ordinary implementation work. The required full suite took 314.236 seconds
on the feature branch and 292.904 seconds after local integration; failed
closeout runs repeated it while exposing a live-state assertion, a generated
secrets baseline update, and stale bytecode in the pre-existing main checkout.
The current cadence still calls for focused checks during edits and one full
gate at stable closeout. The gate order and state-sensitive preflight were revised in the fast local
closeout change above. Measuring the slow unittest cases remains a separate
follow-up before any suite-policy change.

Jeff narrowed the fix to the local development cadence; GitHub Actions
remains unchanged. During edits, run focused `unittest`, Ruff, and ty checks.
Pre-commit runs staged-file Ruff lint/format and detect-secrets checks without
a full test suite or metrics reports. At stable closeout, run the complete
active-version quality gate once. Edits to existing source files use the
standalone gate. Full offline hygiene is for package layout, shipped resources,
metadata, lockfiles, build rules, or artifact-validation changes; it invokes
the quality gate directly once, then checks docs, hooks, and a fresh artifact
pair. Documentation and governance edits use their focused checks. Reserve
the Python 3.12 source/installed-wheel check for
version-sensitive changes and release readiness. The matrix subprocess-timeout
concern from T2.2 review remains a separate follow-up.

## Decisions and boundaries

Jeff explicitly authorized this handoff and ordinary Git sync. That covers a
checkpoint commit and ordinary push; it does not authorize a tag, package
publication, GitHub release, or q4xpcc edits. T3.1 guarded Git-sync tooling
remains a separate specified child. No release is authorized.

Identity and native-FDR-kernel migration: implemented and verified, but unreleased.
Completed implementation plan:
`docs/superpowers/plans/2026-08-09-xplane-fdau-identity-fdr-kernel-migration.md`.
The next canonical vertical slice retains measurement, binding, observation, sample, frame, timing, and quality contracts. ARINC and FDM/FOQA support remain
inside this repository's approved scope.

`D1.1` canonical C1-C4 design approval is verified.
`D1.2` acquisition, recording, projection, and pinning contract design is verified.
`D1.3` reviewed q4xpcc Phase 24A consumer handoff is verified.
`I1.0` is eligible as the next reportable external action.

`I1.0` now permits Phase 24A specification and plan reconciliation because `D1.3` is verified.
`I1.1` permits delivered contract-model, schema, fixture, and runtime adoption only after `C4.4`.
`I1.2` permits live XPLM acquisition adoption only after `A1.9`.
The reviewed brief is `docs/architecture/q4xpcc_phase_24a_contract_handoff.md`.
Do not edit q4xpcc from this repository.
