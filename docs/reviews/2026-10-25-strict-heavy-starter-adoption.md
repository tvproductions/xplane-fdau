# Strict heavy starter adoption evidence

Observed 2026-10-25. Owner: Jeff / tvproductions and the FDAU implementer.
Plan: [strict heavy onboarding](../superpowers/plans/2026-10-25-strict-heavy-starter-onboarding.md).
Spec: [approved design](../superpowers/specs/2026-10-11-skills-first-native-adoption-design.md).

## Current acceptance continuation — October 26, 2026

Subsequent direction: Jeff deferred cognitive work and requested Lizard
remediation. The [upstream patch qualification](2026-10-26-lizard-inline-qualification.md)
records zero discovery errors against the unchanged FDAU corpus with the draft
parser. The released installed analyzer remains unchanged pending upstream
delivery and reviewed adoption; neither this draft nor the cognitive deferral
turns A18 into PASS.

This observation supersedes the historical pending-CI and worktree descriptions
below. The integrated candidate is main
`8bcef360b2728ea4c07b3d41874bc3dd661f051f`. This continuation begins from a clean
checkout and changes acceptance evidence only; the retired onboarding worktree
is not recreated. STRICT acceptance remains incomplete.

**A09 now passes for that candidate.** The existing
[CI run 40251399123](https://github.com/tvproductions/xplane-fdau/actions/runs/40251399123)
ran on a main push at that exact SHA. Its `quality`, `artifacts` and
`installed-wheel` jobs all completed successfully on Ubuntu with Python 3.12.15
and uv 0.13.5. Quality ran Ruff check, format check, ty and **656 unittest tests
in 31.430 seconds**, ending `OK`. Artifact steps built with `--no-sources`,
checked strict metadata and inventories, and passed the wheel to the separate
installed smoke job. This session only read existing results; it performed no
push, workflow dispatch, tag or release. Other successful runs at the same SHA
are Dependabot activity and are not counted as acceptance evidence.

Fresh-session discovery advertises the selected Superpowers and gz-skills
entry skills and the project template-update skill. Their instructions were
invoked/read in this session. Native inventory reports SP 7.0.0 and gz-skills
0.8.0 enabled from `skills-first-starter`, with competing sources and Backplane
disabled. Actual cached Git revisions match the bundle, and the selected setup
helper reports the existing profile as `heavy`. The shared marketplace checkout
matches starter `c0a6945b2170e1cf5bee3e80738916f5b62d13a5`.

A live release check still selects starter v0.6.0. Read-only inspection of
upstream main `eef2e858bba709988eb859b17739d2989d8825ab` still describes the
cognitive extraction/qualification prerequisite; it supplies no released
replacement integration contract. No template, plugin, package or policy update
is applied. PyPI still reports Lizard 1.24.3 as latest. A native recheck of the
four affected scopes reproduces the original discovery omissions and evaluator
exit 2: config line 41, reader lines 94/96, sink lines 35/42/45/47/49/51, and
identity-test line 16. These ten omitted definitions remain measurement errors.

The runtime, test, tooling, lock and CI inputs have no Git diff from the
previously measured `528ff96` candidate. All three mutation-target SHA-256
values match the prior receipt after CRLF-to-LF normalization. Raw working-file
hashes differ because this checkout uses CRLF; both forms are retained rather
than claiming byte identity. The completed 1,430-job mutation review and
656-test coverage measurement remain preserved, not rerun or relabeled as new
measurements. Their bounded survivor dispositions remain applicable to the
unchanged Python source.

New local-only raw observations are in
`.superpowers/sdd/2026-10-25-strict-heavy-starter-onboarding/acceptance-2026-10-26/`:
CI run/job JSON and logs, upstream policy observations, the Lizard recheck,
mutation-source comparisons and dependency-audit diagnostics. The linked GitHub
run is portable evidence; ignored local files are not available from a fresh
clone.

**A17 now passes for the current lock and Windows/Python 3.12.15 selection.**
The exact all-groups hashed export was audited by pip-audit 2.10.1 with
`--no-deps --disable-pip --require-hashes --format json --timeout 30` and a
fresh `--cache-dir`: **128 dependencies, zero skipped, zero known
vulnerabilities, exit 0**. The native run completed in about five seconds.
The export preserves environment markers; this result does not claim auditing
dependencies excluded by the selected environment.

The original default-cache command stalled again. An offline native parser
probe collected 128 dependencies in 0.093 seconds; an ordinary Requests query
and the auditor's PyPI service query each completed in about 0.11 seconds.
A 20-second native CLI stack probe located the wait in
`pip_audit._cache._SafeFileCache._set_impl` / `tempfile._mkstemp_inner`, while
creating a cache file. Changing only to a fresh isolated cache allowed the
complete native audit to pass. This establishes a cache-path-specific failure,
not its underlying filesystem cause. The existing user cache was not deleted
or repaired. The original owned audit tree was stopped after identification;
its interrupted nonzero result is retained separately from the successful run.

The repeatable acceptance sequence is a locked all-groups `uv export` with
`--no-emit-project --format requirements.txt --output-file <export>`, followed
by `uv run --locked --all-groups python -m pip_audit --requirement <export>`
with the flags above and a newly created temporary cache directory. Both the
export and native audit are retained; no second resolver, package change,
advisory suppression or analyzer substitution was used. The normal aggregate
still selects the existing default cache and can encounter that local failure;
the explicit isolated-cache invocation is the passing acceptance command.

Lock SHA-256:
`7e8bd00119328e4a490be8ad1598fd796cf3a7a5f57e283ccc870b9bc2b74ad4`.
Export SHA-256:
`7c370d80df871de6ac8fd6d34a0ff92d04eae03d56dafcf225c83537f8fd031c`.
`audit-summary.json` and `vulnerabilities-isolated-cache.log` retain the counts,
exact cache location and raw native output. This closes the network-audit and
exact-commit CI proof gaps. Required cognitive analysis and the four Lizard
scope errors remain open; deferred Backplane readiness remains separate.

## Scope and source identity

This is brownfield first adoption, not a release or an already-completed template
upgrade. The user explicitly selected heavy and approved the plan. Backplane
remains disabled; FDAU requirements and BACKLOG/HANDOFF remain authoritative.
Cognitive analysis is UNKNOWN pending the external gzkit library extraction and
shared starter contract. No local substitute or acceptance waiver is authorized.

Starting main HEAD: `3a5211bfe3c1ab80e25758fce61356dd6ef7cbef`.
Implementation branch: `chore/strict-heavy-onboarding` in
`.worktrees/strict-heavy-onboarding`. Main already contained the uncommitted
approved specification and new plan; they were copied into the isolated branch,
and the originals remain preserved on main. The separate pre-existing
`chore/dependency-refresh-2026-10-18` worktree is outside this change.

Released starter: v0.6.0 / `c0a6945b2170e1cf5bee3e80738916f5b62d13a5`.
The live latest-release endpoint still identifies v0.6.0. A separate temporary
checkout resolves the annotated tag to that commit. Its own pinned uv 0.13.1 /
Python 3.14.8 environment passed bundle/both-catalog validation and the read-only
backport assessment. This helper environment is separate from FDAU; its unused
legacy cognitive dependency is not installed in FDAU or used for acceptance.

The shared catalog selects SP v7.0.0, gz-skills v0.8.0 and disabled Backplane.
Official releases now include SP v7.0.1 and gz-skills v0.8.3; retain the reviewed
released catalog rather than inventing FDAU-specific component substitutions.
Installed/enabled old-source `gz-skills@gz-skills` is 0.8.3, while FDAU's old
configuration asks for 0.5.0. Other native copies are disabled here. Installation
and loaded-source reconciliation are pending, not inferred from cache presence.

Rollback references are the starting HEAD plus the preserved approved-document
diff and native inventory in the ignored plan workspace. Main's old Superpowers
junction/target remain untouched. No remote push, tag, release or external
repository edit is included in this work.

## Exact environment and candidate tool selection

Initial isolated environment: uv 0.13.5; managed CPython 3.12.15, AMD64, with its
own `.venv` and editable import rooted in this worktree. The original frozen
sync succeeded. The uv_build range still selects the older family and needs
reconciliation. Python's official 3.12.15 release and current uv 0.13.5 release
were checked; the latter also updates managed-Python build trust material.

Official PyPI release metadata was checked for every baseline tool. These are
**candidates**, not compatibility/installation passes. Package metadata admits
Python 3.12.15; actual installation, probes and project checks remain required.

| Tool | Candidate | Selected family / purpose |
| --- | --- | --- |
| uv / uv_build | 0.13.5 | 0.13.x; exact resolver/build inputs |
| Ruff | 0.17.2 | 0.17.x, already entered by existing 0.17.0 lock; strict routine rules |
| ty | 0.0.91 | Current 0.0.x beta; revisit stable release / scoped maintenance |
| pre-commit | 4.7.0 | 4.x routine hook runner |
| Cosmic Ray | 8.7.0 | 8.x bounded mutation |
| Lizard | 1.24.3 | 1.24.x complexity; parser/corpus proof pending |
| cohesion | 1.2.0 | 1.x responsibility review |
| Interrogate | 1.7.0 | 1.x documentation presence |
| Vulture | 2.16 | 2.x dead-code candidates |
| Bandit | 1.9.4 | 1.x security analysis |
| Coverage.py | 7.17.0 | 7.x branch and statement coverage |
| deptry | 0.25.1 | 0.25.x dependency declaration analysis |
| pip-audit | 2.10.1 | 2.x exact-export advisory analysis |
| Import Linter | 2.15 | 2.x project boundary contracts |
| detect-secrets | 1.5.0 | 1.x retained explicit secret controls |
| Cognitive analyzer | Unavailable | External extraction; no fabricated package/pin/API |

This is a scoped onboarding update, not a completed full dependency refresh.
Original documentation/artifact dependencies keep their separate purposes.

## Baseline measurements and known adapter defects

The isolated, unmodified tooling baseline passed **604 unittest tests in
366.153 seconds** on Python 3.12.15. Focused governance/documentation checks
passed 42 tests, the strict backlog audit/next found no findings, ty passed and
strict MkDocs built successfully. These observations establish a baseline,
not acceptance of the revised engineering configuration.

Legacy Xenon C/B/A over `src/xplane_fdau` passes. Diagnostic Ruff C901 at 20
over runtime/tests/tools/project adapters identifies five functions: backlog
`_backlog_link_findings` (24), `_roadmap_findings` (23), `_backlog_findings` (27),
and dependency-refresh `collect_status` (24), `_remaining_constraints` (22).

Diagnostic Lizard 1.24.0 over 93 Python files measured 1,384 functions with an
overall mean about 3.48. Several test/tool/adapter functions exceed 20, and
`tools/dependency_refresh.py`, `tools/runtime_imports.py` and backlog rules
exceed the module-mean ceiling 10. The diagnostic name/line comparison also
reports mismatches requiring investigation with the selected analyzer; it is
not an accepted function-discovery proof. Reports preserve original paths,
hashes and measurements in the ignored workspace; do not compare metric names
as if they were equivalent counts.

The required pre-change dependency status ran but returned nonzero: its
preview uv advisory parser rejects current advisory records, and its bounded
Index reader rejected the coverage response as untrusted or oversized. No
advisory-free or complete-refresh claim is justified. Preserve guards and
diagnose the actual response shapes/size before changing this adapter.

## Task 2 verification

The exact selected environment is installed: Python 3.12.15, uv/uv_build
0.13.5, Ruff 0.17.2 and ty 0.0.91. Routine and deeper dependencies are separated;
all reviewed groups synchronized exactly and the lock check passes. Explicit
Ruff/ty targets are Python 3.12 and project-owned adapters are analyzed.
Strict Ruff check/format and ty pass over 105 Python files.

Regression evidence: eight original exact-pin/source/matrix assertion failures
became green; 59 focused source/refresh/matrix/metadata tests pass. Another 188
runtime/configuration/immutability/tool tests and 132 backlog/import-boundary
tests pass. Existing intentionally invalid-input tests retain their runtime
checks using dynamic operations; no blanket lint/type exclusions were added.
Python 3.12 aliases are annotation-only; existing consumers perform no alias
introspection. Exception cause rewrites retain the causes set by existing helpers.

Two observed source defects were reproduced with assertion-level failing tests:
current uv advisories use dependency/fix_versions; coverage's official Index is
6,212,381 JSON bytes and 5,259,255 HTML bytes, both beyond the former 5 MiB cap.
The parser now preserves advisory identity/fix versions, and an 8 MiB bound
retains official-origin/media/oversized rejection tests.

The corrected audit exposed 18 advisories across certifi, filelock, gitpython
and virtualenv. Only those four affected packages were upgraded within existing
constraints: certifi 2026.10.23, filelock 4.2.4, gitpython 3.2.1 and virtualenv
21.14.13. Current uv audit reports zero vulnerabilities/adverse statuses across
133 audited packages. The original status command now returns no pre-apply
blockers or current findings. Required pip-audit/export acceptance is still pending;
this uv audit is supporting evidence, not its replacement or a full refresh claim.

CI, installed artifacts, deeper compatibility and cognitive proof remain pending.

## Task 3 candidate verification

The local quality aggregate now invokes only locked Ruff check, Ruff format,
ty and unittest, once each. All reviewed groups are explicit because routine
unittest also verifies repository tooling. Hooks enforce the same four checks;
ty/unittest run once without per-file arguments. Hygiene uses its all-files
hook invocation as the single routine suite, retaining lock/backlog/docs and
safe artifact checks. The previous direct second quality invocation is removed.

Ten assertion-level negative controls became 33 passing focused tests, with
strict whole-source lint/format and ty passing. CI/readiness YAML uses verified
immutable Action commits: checkout v7.0.1, setup-uv v10.3.2, upload-artifact
v7.0.2 and download-artifact v8.0.2. Every setup records uv 0.13.5 and Python
3.12.15; the duplicate CI unittest job is removed and artifact handoff remains.
No exact-commit remote CI result is available yet.

The native pre-commit hook was installed after observing no pre-existing hook.
Its launcher uses the retained feature environment; after verified main
integration it must be reinstalled from main before feature-worktree removal.
The Task 3 commit observes actual hook execution; whole-candidate all-files
hook proof belongs to stable hygiene to avoid repeating the same full suite.

## Commit-hook isolation incident and correction

The first installed-hook run passed lint/format/ty but failed unittest. Git's
repository-local hook variables redirected disposable fixture Git operations
into the feature repository. The fixture commits changed its branch ref/index
and set the shared repository bare flag. All working files survived. Recovery
preserved the fixture tip under a local recovery ref, restored the recorded
Task 2 feature HEAD/index (37cb6e3) without checking out or discarding working
files, and restored non-bare operation. Main remained at 3a5211b and the unrelated
worktree branch remained at f81c4c2. A recovery copy of the affected configuration
and failed-hook output is retained in ignored execution evidence.

A real two-disposable-repository regression first failed, then passed after
clearing Git's documented repository-local routing variables in fixture Git
operations and explicit-root backlog policy/evidence/report reads. It verifies
both fixture repository creation/reading and preservation of the sentinel's
HEAD, index and config. Unrelated process/user settings remain inherited.
The full-hook retry is required before claiming installed enforcement passes.

Three other failures were ordered __all__ snapshots after Ruff sorted exports;
export membership and identity/importability are unchanged. The checks now use
exact multiset comparison, retaining rejection of missing/extra/duplicate names
without freezing incidental ordering. Seven focused public-API/isolation checks
and strict static checks pass. This does not close the broader weak-test audit.

## A01–A18 acceptance matrix

### Current implementation observations

The installed Task 3 commit hook retry passed all four checks at `a28d084`.
The prior incident is corrected by the real two-repository isolation regression;
the earlier sentence requiring a retry records its state before that observation.

Released native configuration is now applied through the verified starter helper.
No-op, conflicting-content, changed-pin and symlink refusal probes passed without
overwriting protected fixture bytes. The native marketplace was initially cached
at the older `b6f76dd` revision; the scoped native upgrade brought it to the exact
selected `c0a6945` revision. Installed Superpowers and gz-skills Git HEADs match
the shared catalog's full component pins. Native add changed two global disabled
defaults to enabled; those two original false tables were restored surgically.
All native user plugin/marketplace tables match the captured before state.
Project native inspection enables the selected pair and disables Backplane;
the outside-project control activates neither starter source. Old installed
copies and main's legacy junction/target are preserved.

The selected upstream setup helper initialized settings and recorded the user's
explicit heavy choice. A fresh read-only native Codex session subsequently
discovered and read the exact selected `superpowers:using-superpowers`,
`gz-skills:gzs-router` and project `update-gz-template` skill. It verified entry
bytes/source revisions and reported no active duplicate source. Temporary-path
access warnings and a failed remote catalog request were reported; no whole-stack
or current-upstream freshness claim follows. Parent-session outside-project
control is separate evidence. This supersedes earlier pending native-discovery
notes, and does not certify Python engineering acceptance.

Explicit analysis now retains original source hashes, reconciles native Lizard
function locations with AST declarations, runs independent static dimensions
after failures, and returns nonzero for the cognitive UNKNOWN prerequisite.
Real fixtures cover 20/10/5 boundaries, malformed reports, missing/escaping/linked
source, original inline suites and function-free modules. Real Import Linter
accepts the actual graph and rejects all twelve forbidden direct/indirect fixture
edges. Exact export tests preserve hashes, disable the second resolver and prove
cleanup. Reports are created exclusively; an existing report survives untouched.

Observed runtime analysis: Interrogate 41.1% against 40%; deptry, Vulture and
three import contracts pass. The first full static run exposes five C901
violations, real security-review findings and four Lizard discovery mismatches.
Dependency-refresh responsibilities were subsequently separated without changing
their guarded workflow: 29 consuming tests pass; C901 passes for that module;
native Lizard maximum is 20 and module mean 9.75, versus 57/14.33 before.
Other required findings remain open; this is not a clean whole-project analysis.
The secret scan updated two existing reviewed fixture line numbers and its
timestamp only; no finding was removed or newly blessed.

The bounded disposable Cosmic Ray session passed its unmodified 48-test baseline
and completed 1,436 mutations: 1,199 killed, 236 survived and one incompetent.
The incompetent result was an actual CP1252/UTF-8 decoding error, reproduced by
a subprocess fixture and corrected by explicit UTF-8 bootstrap streams. The
survivors and affected native rerun remain review/acceptance work; no percentage
waiver or complete mutation claim is made. The source checkout was never mutated.

The first pip-audit attempt exceeded its 600-second total deadline. Windows
launchers left child processes; only the identified audit-owned tree was stopped.
A real disposable parent/child regression now proves tree termination before
temporary cleanup. The retry uses the locked environment's current interpreter,
explicit hashes, no dependency resolver and bounded process-tree cleanup.
Until a successful native result is observed, dependency audit remains UNKNOWN;
the separately passing earlier uv audit is not substituted for required pip-audit.

Current focused evidence includes 49 analysis/mutation/refresh tests, 43
archive/native-configuration/installed-smoke fixtures and 57 governance/docs/API
tests. Strict MkDocs and full Ruff/format/ty checks passed before the latest
bounded refresh refactor; its own focused static and behavior checks pass.
Three affected obsolete wording snapshots were removed; real configuration,
command composition, archive, import and public-API controls remain. The broader
test-quality audit is still open. Final candidate hygiene, coverage, fresh
installed artifacts, independent branch review and exact-commit remote CI remain
separate observations below. No remote operation or main integration occurred.

Each row records actual status, applicability, executed scope and remaining
proof. UNKNOWN is not PASS. All required rows must pass for strict acceptance;
Backplane whole-stack readiness is independently deferred.

| ID | Applicability / observed status | Evidence / remaining work |
| --- | --- | --- |
| A01 | PASS for initial identity/scope/rollback capture | Starting HEAD, dirty-document provenance, isolated branch, native inventory and preserved main recorded above; update at candidate closeout |
| A02 | PASS on the reviewed candidate | Installed src package, CLI and external import-origin smoke pass |
| A03 | PASS | Exact uv_build 0.13.5 declaration; actual pure wheel built from sdist, Generator uv 0.13.5 |
| A04 | PASS for current declared scopes | Recorded effective configuration/provenance; complete runtime/test/tool/adapter Ruff/format/ty checks pass |
| A05 | PASS for selected execution lane | Exact managed 3.12.15 locally and externally; py312/3.12 tool targets and immutable CI inputs reconciled; October 26 exact-commit CI also passes |
| A06 | PASS for recorded selected families | Dated official release/compatibility review and actual installation/gates; no whole-stack latest-release claim |
| A07 | PASS | Exact groups/lock selection; offline frozen execution and lock check pass |
| A08 | PASS for the four routine checks | All-files installed hooks pass Ruff check, format check, ty and full unittest; deeper acceptance remains A18 |
| A09 | PASS for `8bcef36` | Local installed-hook enforcement passes; October 26 observation confirms quality, artifact and installed-wheel jobs in CI run 40251399123 |
| A10 | PASS | Project runtime dependencies empty; fresh wheel publishes no Requires-Dist; dev/build tools retained outside runtime |
| A11 | PASS | Actual offline no-sources build explicitly builds wheel from sdist; exact inventories and hashes retained |
| A12 | PASS | Fresh wheel-only external 3.12.15 environment passes CLI/resources/imports/canonical/public-value smoke |
| A13 | PASS | Installed py.typed and public annotations; external ty accepts valid bytes consumer and rejects assigning bytes to int |
| A14 | N/A | One distribution and no uv workspace declaration; installed/build inventories confirm the single-package boundary |
| A15 | N/A for alternate/private-source variants | No tool.uv.sources/private index declarations or corresponding runtime dependencies; standard registry lane applies |
| A16 | N/A for host/native/container variants | Delivered pure-Python wheel/sdist has no simulator plugin, native binary or container artifact; adapters remain external |
| A17 | PASS for the recorded lock/environment | October 26 native pip-audit with isolated cache: 128 dependencies, zero skipped, zero known vulnerabilities; exact hashes and command retained above |
| A18 | FAIL / UNKNOWN | Completed bounded mutation/security dispositions and current coverage are retained; four Lizard discovery errors and required external cognitive proof still prevent complete measurement |

## Reviewed candidate verification

Independent whole-branch review covered starting base `3a5211b` through `a28d084`
plus staged tree `59cbb20b7e77ccf7b05072f7dc749388b8a9ffd7`. It retained no new
Critical/Important/Minor defects and judged the foundation suitable for continued
governed onboarding, without certifying STRICT acceptance. Its attempted focused
test run hit sandbox user-temp ACL errors and supplies no regression/pass evidence;
the parent-owned approved native checks below supply execution evidence. It did
not independently certify freshness, native activation, every-platform cleanup,
security clearance, mutation strength, artifacts, coverage or remote CI.

On that unchanged source candidate, full offline hygiene exited 0: lock, backlog,
strict docs, all-files four-check hooks and fresh artifact pair validation passed.
The separate Coverage run passed **630 unittest tests in 404.823 seconds**.
It measured 2,414/2,539 statements (95.08%) and 868/946 branches (91.75%),
94.18% combined, against the retained 40% floor. Standalone cohesion 1.2.0 also
measured invented shared-field versus split-field classes at 100% versus 50%;
this validates the selected CLI without inventing a universal acceptance floor.

Retained artifact pair was built offline with `uv build --no-sources`; the log
explicitly reports “Building wheel from source distribution”. Fresh strict
inventory validation passed. SHA-256 values:

- sdist: `235ba653b978541a37418beb63662bf5635c0e7cead8b31f3ef3a961d78aff50`
- wheel: `867c0a4cee3c468b8843ccafec2b4660326a7dd2d034bc3a61cd93c886b6ae3e`

A new external managed Python 3.12.15 environment installed that wheel only,
offline with no index/dependencies. Installed smoke passed outside the checkout;
origin is the external environment's site-packages. The installed typing marker
exists. ty 0.0.91 accepted the valid public canonical-bytes consumer and rejected
the invalid bytes-to-int assignment, proving consuming typing behavior rather
than marker presence alone. Local raw paths/results remain in the plan workspace.

Current deeper analysis exits **2**, with cognitive UNKNOWN, four Lizard discovery
errors, 1,456 discovered functions, maximum 49 and weighted project mean 3.4904.
Ruff C901 still flags three backlog-tool functions. Lizard also exposes existing
function limits in backlog adherence/edit/lifecycle/rules, hygiene, three test
fixtures and module means in backlog rules (13.0) and runtime_imports (10.8).
Security findings and the 236 mutation survivors still require disposition and
any necessary correction. No required finding was suppressed or limit weakened.
The single encoding-incompetent identifier mutation was rerun natively after
the UTF-8 fix: normal/killed, with original source hash unchanged. The original
batch is preserved; it is not relabeled as a new complete mutation run.

Both pip-audit attempts reached their 600-second total deadline. The corrected
runner stopped the second owned process tree and cleaned its temporary export;
no further retries are planned in this execution. Required network proof remains
UNKNOWN. These results do not authorize a merge, remote sync or release and do
not complete Task 4 or overall STRICT acceptance.

## Ownership and remaining work

### Resumed Task 4 remediation checkpoint

Resume verified feature HEAD `ea50bf03824dd37ceaacfbc21dcf7f4d87ae7b28`
and preserved the twelve existing tooling/test edits. Locked all-groups uv
backlog audit and next returned no findings; C1.4 remains unselected. Native
inspection confirmed the selected SP 7.0.0/gz-skills 0.8.0 sources enabled and
their cached Git revisions matching the bundle. This is current installation
evidence, separate from the earlier fresh-session discovery observation.

The retained complexity remediation was preserved. Additional public-behavior
tests protect Unicode scalars U+D7FF/U+E000, exact primitive types despite caller
equality overrides, irrelevant-field rejection, and deterministic payload error
tiers/property order. Expectations use literal bytes and paths, with no private
signature or prose snapshots. No runtime library implementation changed.

Native differential controls now account for the 121 round-2 survivors:

| Group | Observed disposition |
| --- | --- |
| Unicode boundary rejection | Three survived before the new tests; all three now killed |
| Optional-field filtering | Five killed by existing provenance tests omitted from the original selected suite; no duplicate tests added |
| Exact primitive/omission checks | Eleven now killed, including four follow-up controls; two follow-up controls were already killed by the first new tests |
| Payload error precedence | Four survived before the new cases; all four now killed |
| Reviewed equivalents | 95 mapped individually to current public callers, closed vocabularies, normalized Enums, deferred annotations, redundant checks or explicitly bounded supported-CPython behavior |
| Open questions | Two endpoint-object identity cases and one collection-count error-tier reconciliation |

These are **23 additional differential kills**, not a fresh full mutation batch
or proof that arbitrary string/object identities are interchangeable. Runtime
source hashes remain unchanged. The array-count mutant is not cleared by
freezing current behavior: the design calls general collection bounds shape
limits, while current count checks report semantic errors. The shared taxonomy
question also affects the retained allow-list limit assertion. No error priority
or runtime correction was invented to close that discrepancy.

Scoped independent review dispositioned all 22 retained Bandit findings:
19 contextual subprocess/import warnings, the baseline-path false positive,
and two retained advisories concerning executable lookup and redirect trust.
No actionable security defect was established; this is not an analyzer-clean
measurement or blanket suppression. The original report remains preserved.

Interactive Python commands and native mutation children used uv. Before the
checkpoint save completed, inspection found the previously installed Git hook
itself still launched pre-commit directly with the venv interpreter. That launch
violated the all-Python-through-uv instruction. The owned commit/test process tree
was stopped without a commit; its incomplete output is not acceptance evidence.
The original launcher is preserved locally. Its replacement invokes pre-commit
through locked all-groups uv with the same feature environment, native hook
arguments and configuration, and fails if uv is unavailable. It must retain this
uv-only property when reinstalled from verified main before worktree removal.
Five subprocess fixture modules now launch through the locked project environment; the descendant
itself signals readiness in the process-tree cleanup test. Mutation composition
now uses explicit project selection through uv for baseline, Cosmic Ray and
mutant tests, and includes the existing provenance module. Dependency-audit
composition likewise uses locked uv, retaining hashed export, no second resolver
and the bounded deadline. Five command-boundary assertion failures preceded
these two tooling corrections; 20 focused analysis/mutation tests subsequently
passed. No network-audit retry or full native mutation batch was executed.
The separate external dependency matrix still constructs direct interpreter
commands and must be reconciled before it is next executed under this policy.

Current focused contract verification passed 76 tests; whole-scope Ruff
lint/format and ty passed. Scoped test and command-composition reviews retained
no new defect after correcting descendant readiness. Stable checkpoint saving
uses the corrected installed four-check commit hooks; the execution ledger records their
actual result rather than inferring it from these focused checks.

Current native Lizard remeasurement discovers 1,512 functions, maximum 20 and
weighted project mean 3.4153, with no measured module above 10. Its four original
discovery mismatches remain errors and the evaluator still returns 2. Current
Bandit remeasurement retains the same 22 finding categories with no analyzer
errors. These raw reports do not convert reviewed warnings or missing functions
into a clean measurement.

Local-only supporting artifacts are under the existing plan workspace:
`task4-unicode-*`, `task4-optionals-existing-tests*`,
`task4-exact-types-*`, `task4-payload-precedence-*`,
`task4-contracts-current.log`, `task4-uv-composition-red.log`,
`task4-uv-composition-green-retry.log`, `task4-uv-child-readiness.log`,
`task4-bandit-disposition.md`, `task4-survivor-disposition-review.md`,
`task4-test-remediation-review.md` and `task4-uv-composition-review.md`.
The stopped attempt is `task4-resume-commit.log`; the corrected launcher attempt
is `task4-resume-commit-uv.log`, whose result must be read before claiming a save.
Raw mutation IDs/diffs and per-ID dispositions remain linked there. Prior dated
coverage/artifact measurements are not relabeled as current-candidate proof.
Task 4, Task 7 and STRICT acceptance remain incomplete; cognitive extraction,
four Lizard omissions, timed-out network proof and exact-commit CI stay open.

Environment/metadata/refresh safeguards: plan Task 2, A04–A08/A10/A18.
Routine composition/hooks/CI: Task 3, A08/A09.
Analysis and affected tool/test/adapter refactoring: Task 4, A18.
Native managed files and packaging: Task 5, A01/A03/A11–A13.
Policy, release/version obligations and current summaries: Task 6.
Candidate measurements, installed artifacts, independent review and native/CI
observations: Task 7. Cognitive extraction belongs to Jeff/upstream maintainers
outside this repository; other tasks can proceed without closing that gap.

Source authority: [starter release](https://github.com/tvproductions/gz-skills-first-starter/releases/tag/v0.6.0),
[Python 3.12.15](https://www.python.org/downloads/release/python-31215/),
[uv 0.13.5](https://github.com/astral-sh/uv/releases/tag/0.13.5),
[Ruff 0.17.2](https://github.com/astral-sh/ruff/releases/tag/0.17.2),
[ty 0.0.91](https://github.com/astral-sh/ty/releases/tag/0.0.91),
and each named package's official PyPI JSON release endpoint. Local raw probe
responses/commands live in the ignored plan workspace and are not portable
proof of future candidate acceptance.

## Collection-shape and execution follow-up

The next bounded continuation starts from feature commit `f88290d`, preserving
the existing worktree and selected SP 7.0.0/gz-skills 0.8.0 sources. Backlog
audit/next passed through locked all-groups uv; C1.4 remains unselected.

Jeff explicitly resolved the collection-taxonomy question: the general 65,535
collection ceiling is a shape limit. Oversized inline vectors/arrays and payload
allow-lists now raise `ContractShapeError` at the containing array before any
element-domain or semantic failure. Constructors and private nested readers share
the shape check. Empty vectors and empty allow-lists retain their semantic
minimum constraints; declaration-specific lengths are unchanged. Regression
controls cover the accepted boundary, wrong element primitives, null, overflow,
non-NFC text, competing fields and preserved JSON number tokens. The initial
assertions failed against the former semantic classification before correction.

Native differential controls cover the newly shared array-shape function in a
disposable source copy, with import-origin checks and uv-only Python children:
42 normal results, 30 killed, and 12 reviewed equivalents. Eleven survivors
change deferred private annotations, which current runtime callers do not
evaluate; one changes a private signature compatibly with all three callers.
No meaningful survivor remains in this changed-function group. The old
phase-moving count mutation no longer applies to the corrected implementation;
it is superseded, not relabeled killed. This is not a fresh full mutation batch.

Independent endpoint review bounds the two remaining identity mutations to
current data-only public paths on CPython 3.12.15. Both differ only when given
the live private upper-bound integer object, which no current public producer
returns. Decimal/JSON/bytes conversion, `sys.maxsize`, separately compiled
literals and arithmetic endpoint inputs passed under calibrated in-memory
mutations. Private introspection/module mutation, other interpreters and future
constant-exposing APIs are excluded. No private-constant regression snapshot was
added. The earlier 95 equivalence dispositions remain historical and individually
mapped; this follow-up does not certify every current mutation job.

External source tests, wheel smoke and its nested installed CLI now launch
through uv. External commands use an explicit interpreter with `--no-project`
to preserve wheel-only origin; their environments are prepared independently
from the exact reviewed pin/export. Project-local matrix tools use locked
all-groups execution. Command-boundary assertions failed before both corrections;
the focused matrix and installed-smoke checks subsequently passed. A real
external uv launch confirmed Python 3.12.15 and installed-package origin.

A fresh external wheel/sdist pair passed the default source-independent
sdist-to-wheel build, strict metadata and exact inventory validation. The wheel
passed actual installed smoke and both collection-shape controls in a newly
created wheel-only Python 3.12.15 environment. The retained local path and
artifact hashes are recorded in the execution ledger. No external source matrix
or repeated full acceptance suite is inferred from this smoke.

The refreshed security scan identified five public Git revision pins missing
from the existing secrets baseline. Jeff explicitly approved their individual
false-positive entries after native source revisions were verified. Only those
five entries were added; existing entries, detector settings and the baseline
timestamp were preserved. This is not blanket suppression or regeneration.

The bounded code review found no actionable defect. Installed uv-only hooks
supply the stable checkpoint's complete routine gate; its actual result belongs
in the ledger and retained command log. Focused results and prior gates do not
substitute for that observation. Current analysis still preserves the cognitive
UNKNOWN and four native Lizard discovery errors, along with reviewed Bandit
warnings. Jeff reconfirmed the cognitive extraction is unavailable. Network
proof remains timed out and remote exact-commit CI remains unobserved. Coverage
and complete mutation acceptance must be reconciled against the final candidate;
older measurements are not relabeled current. Tasks 4/7, integration and STRICT
acceptance remain open.

Local evidence is under the existing plan workspace: `continue-count-*`,
`continue-matrix-*`, `continue-smoke-*`, `continue-endpoint-alias-review.md`,
`continue-remediation-review.md`, `continue-artifact-path.txt`, and refreshed
`continue-analysis*` reports. The ledger preserves the exact scope, mistakes,
corrections and remaining actions. No integration, remote sync or release was
performed.

## Resume-session source review and local integration direction

Live GitHub release queries during the resume session still report starter
v0.6.0 (`c0a6945b2170e1cf5bee3e80738916f5b62d13a5`) as latest published.
Its selected SP 7.0.0 and gz-skills 0.8.0 pins agree with the feature bundle,
native project configuration and native plugin inventory. Upstream latest SP
is 7.0.1 and gz-skills is 0.8.3. SP 7.0.1 improves context gathering and
brainstorming questions and shortens several skills for compaction survival.
Those are relevant improvements, but independently replacing its pin would
break this reviewed released-bundle selection. No component update was applied.
The shared native plugin cache is outside the disposable worktree; retiring
the worktree does not uninstall those shared plugins.

Jeff subsequently directed finishing the work in the durable main checkout.
Local integration now proceeds with verified implementation and the acceptance
gaps explicitly open; this changes integration timing, not the STRICT standard.
Main's original handoff/design/plan bytes and the ignored execution workspace
must be preserved, its environment reconciled through uv, and the shared
uv-only hook redirected to main before retiring the temporary worktree.
No remote synchronization, publication or acceptance waiver follows from this
direction. Cognitive integration, four native Lizard discovery omissions,
network audit proof and exact-commit CI remain outstanding.

**Overall: onboarding in progress; STRICT acceptance incomplete.**

## Task 4, Step 7 — December 31, 2026

The clean checkout at `d6920b8` matched fetched main. The
[handoff](https://github.com/tvproductions/xplane-fdau/actions/runs/52820307868),
[tooling refresh](https://github.com/tvproductions/xplane-fdau/actions/runs/53038894849)
and [lock refresh](https://github.com/tvproductions/xplane-fdau/actions/runs/53045121526)
each passed quality, artifacts and installed-wheel jobs. The backlog audit had
zero findings and recommended waiting at verified C4.4 (5/5).

### A18 discovery and findings

On Windows CPython 3.12.16, `uv run --locked --all-groups python tools/quality.py
analysis --output <fresh-external-path>` measured all four scopes. Both analyzers
read the same 193 files with zero discovery errors. Their counts differ because
GZ Mindload counts nested definitions inside the enclosing function. All 42
qualification controls passed locally. GZ Lite review of the Python 3.12
template-string adaptation remains pending.

| Observation | December 30 | Clean d6920b8 | Step 7 candidate |
| --- | ---: | ---: | ---: |
| Analysis exit | 2 | 2 | 1 |
| Lizard functions | 2,616 | 2,621 | 2,630 |
| Lizard functions above 20 | 16 | 16 | 16 |
| Lizard modules above 10 | 2 | 2 | 2 |
| Cognitive functions | 2,431 | 2,435 | 2,445 |
| Cognitive scores above 15 | 115 | 115 | 109 |
| Files with cognitive violations | 57 | 57 | 54 |
| Vulture findings at 80% confidence or higher | 3 | 3 | 0 |
| Bandit reports | 23 | 23 | 23 |

The December 30 comparison used the retained 0.32.0 analysis report. Seven
source files changed before the clean run. Comparing by path and function,
all 16 over-limit Lizard results matched across Lizard 1.26.2 and 1.26.3.
The cognitive violation set also matched. Only `_inspect_payload` changed
score, from 19 to 24. The table counts overlap.

### Failing controls and corrections

The controls used the unmodified inputs and existing engineering policy.
The 15-point cognitive ceiling failed for each function below. The same
scorer measured the corrected functions and all new helpers.

| File and function | Before → after | Behavior checked |
| --- | --- | --- |
| `.codex/skills/backlog-status/scripts/backlog/adherence.py` · `_metadata_findings` | 19 → 1 | Retain artifact order, source positions and separate date, approval and completion diagnostics. |
| Same file · `_design_findings` | 24 → 12 | Report duplicate and unknown identifiers before checking order. Keep cross-epic decisions independent. |
| Same file · `_plan_link_findings` | 22 → 15 | Preserve historical links, avoid cascading errors for invalid paths and check source and stage for matching children. |
| `tools/dependency_matrix.py` · `_inspect_payload` | 24 → 3 | Reject tooling in either archive before external checks. Accept only approved mirror paths with matching member types. |
| Same file · `run_matrix` | 20 → 13 | Check exact artifacts, marker and hashes before validation. Retain failure paths and installed-smoke order. |
| `tests/test_measurement_definition.py` · `MeasurementDefinitionTests.test_representation_matrix` | 45 → 5 | Preserve each kind and element pair, metadata presence checks, interpolation and unit rejection paths. The intermediate score of 17 still failed. |

Vulture 2.17 returned 3 for three 100%-confidence findings. In
`tests/test_measurement_definition.py:517` the iterator fixture's yield after
raise was unreachable. The lazy generator now fails on first consumption.
In `tests/test_measurement_frame_io.py:46` the nonseekable reader discarded
both seek arguments. The new diagnostic check failed on the original message
and now verifies the default and end-relative origins and unchanged position.
All 84 focused tests across the four affected modules passed. Full-scope
Vulture exited 0. The measurement and binding traversals remain separate.

### Open acceptance

The second analysis completed discovery and still failed. All six selected
functions passed with no new violations. The first remaining cognitive
finding is `load_audit` in `.codex/skills/backlog-status/scripts/backlog/audit.py`
(16). The two module means of 19.5 are in the binding and measurement
`_catalog_validation.py` files. Lizard's overall mean is 3.579, displayed
rounded here only. Fifteen of the 16 over-limit Lizard functions are also
cognitive violations. The remaining one is `tools/dependency_refresh.py`
`_preview_resolution`. Keep the 20/10/5 and 15 limits.

Ruff C901 passed. Bandit exited 1 with 22 low and one medium finding.
The two trees matched by file, rule, severity, confidence, diagnostic and
multiplicity. Each still requires disposition. Both tracked scanning steps
completed with 1,303 reviewed matches. Interrogate passed at 41.3% against
40%. Cohesion emitted its class report and exited 0. Responsibility review
remains open. Deptry passed and Import Linter kept four contracts.

The separate hashed all-groups audit used the existing
`tools.quality_analysis.audit_dependencies` export and bounded runner with
only an isolated empty `--cache-dir` added to pip-audit 2.10.1. It exited 0 in
5.8 seconds for 134 applicable packages with zero skips and zero known
advisories. The previous timeout's cause is unproven. Retain Wily pending
the separate decision. Step 7 and STRICT acceptance remain open.

### Step 7 continuation: backlog adapter

The focused command `uv run --locked --all-groups python -m unittest discover
-s tests -t . -p 'test_backlog_status_*.py' -q` passed all 211 tests in 430.337
seconds on Windows CPython 3.12.16. Ruff lint and formatting and ty passed
on the adapter. These results cover this batch. The earlier full gate and
installed artifacts are evidence for the preceding candidate.

The first outstanding finding was `load_audit` at 16. Measuring the adapter
before this batch found 17 functions above 15. The same function-level
control passed after the changes across all 16 adapter files. The project
thresholds, source paths, exception policy and publication prohibitions
remain in force.

| Module | Function and observed score before → after | Contract checked |
| --- | --- | --- |
| audit | `load_audit` 16 → 10 | A failed input retains the other authorities and their source locations. |
| edit | `_remove_gate_evidence` 17 → 6, `_gate_edit` 18 → 9 | Map wrapped evidence back to its original characters. Preserve line endings and adjoining gates. |
| lifecycle | `_ordinary_plan` 22 → 12 | Keep status handoffs, plan identity and completion evidence independent. |
| parse | `_table` 21 → 14, `_gate_items` 26 → 12, `parse_roadmap` 22 → 11, `parse_backlog` 18 → 2 | Preserve first malformed row, child, gate ordinal and source line. |
| parse_sources | `parse_roadmap_sources` 18 → 12, `_numbered_gate_statements` 18 → 14 | Preserve cross-epic anchors, ordinal gaps and wrapped criteria. |
| report | `render_human` 17 → 11 | Keep source locations, diagnostics, ordering and final newline. |
| rules | `_roadmap_findings` 18 → 8, `_inventory_identity_findings` 17 → 15, `_selection_heading_findings` 17 → 8 | Preserve cycle locations and suppress cascading reports on ambiguous identities. |
| rules | `_release_findings` 29 → 6, `release_authorization_findings` 26 → 0 | Distinguish missing and ambiguous gates. Check the two publication prohibitions independently. |
| backlog_status | `main` 30 → 13 | Preserve dry runs, refused mutations, output failure after publication and the warning against retry. |

The old and new implementations produced identical results for 13 paired
command and diagnostic inputs under a fixed Git observation. The comparison
included human and JSON reports, malformed authorities, usage errors and
publication wording drift. A second comparison matched all 900 gate edits
across wrap points, whitespace, LF, CRLF and missing final newlines. These
were in-memory edits. An independent read-only review found no differences
in the nine adapter scripts.

The complete offline analysis still exited 1. Source hashes matched all 193
files in both engines with zero discovery errors and 42 passing qualification
controls. The 109 previous cognitive violations fell to 92 in 46 files.
All 17 removals were in the adapter and every surviving violation retained
its original score. The remaining split is 48 in the runtime package, 23 in
tools and 21 in tests. Lizard still reports 16 functions and two modules
over their limits, with a project mean of 3.558. Bandit still reports 23
issues. Vulture was clear. The next cognitive finding in report order is
`src/xplane_fdau/acquisition/_frame_validation.py`, `_members` (32). Preserve
the first error, its path and document order when designing a correction.
