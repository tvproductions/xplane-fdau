# GZ Lite development stack

Read the project's `AGENTS.md` and linked authorities first. Preserve its
domain rules, decisions, verification commands and app architecture. These
starter requirements are mandatory. Execute the owning workflow and checks,
record evidence, and report unmet requirements and policy-approved exceptions.
Preserve failing results. Verify installed revisions and discovery separately
from configuration.

## First check every session

**In both lite and heavy, you MUST run one bounded dependency freshness check
at the start of every work session, including on resume.** Read project
instructions and verify native skill sources before the check. Before acting
on the request, compare current selections with stable releases from official sources.

- Check project dependencies, lockfiles, local runtimes and tools, and hook and
  CI pins for each applicable baseline. Follow the project's approved Python
  families and host compatibility requirements.
- Check the adopted `gzlite` template, `superpowers`, `gz-skills`, and
  `superpowers-backplane` independently. Use the source, version and exact SHA
  recorded for each, and compare configured and actually loaded sources where
  applicable. Track Backplane release and readiness while it is disabled.

Reuse recent dated evidence where it still applies. In the first progress update
after the check, flag drift, stale selections and unavailable evidence. Identify
the maintenance needed and continue unrelated safe work if a source is unavailable.
Use `gzs-update-dependencies` in explicit read-only freshness mode. If it is
unavailable, follow
`docs/engineering/verification-policy.md#session-start-freshness-is-a-check`
and `docs/adoption.md#maintaining-the-adopted-stack` directly. Change pins,
locks, environments and native plugin state only in separately authorized maintenance.

**Resolve starter references from the source, version and exact SHA in
`.gzlite/bundle.lock.json`.** Read the named `docs/` sections in that
reviewed starter checkout, or use a project-owned reconciliation with recorded
provenance. If the governing source is unavailable, report the gap and leave
dependent decisions unresolved. Recognize **GZ Lite**, **GZ Starter**, **starter** and
**starter template** as references to `gzlite`. Preserve canonical IDs in
commands and provenance. Route “update the starter” or “check the starter
template” through `gzl-update` in the corresponding update or review mode.
Find it in the `gzlite` plugin on Claude and Codex. Use `docs/updating.md`
directly if the skill is unavailable. Clarify only if the reference is ambiguous.

Both lanes MUST store starter state in `.gzlite/`. Before first adoption
or an upgrade, inspect `.gz-starter/` and `.skills-first/` for legacy state. Follow
`docs/migrating-from-gz-starter.md` to preview and apply a fingerprinted
`gzlite migrate` for recognized legacy state. Use `gzlite freshen` to update
an existing GZ Lite adoption. Preserve recorded provenance, local edits,
and unrelated content. Resolve linked or dual state before retrying.

**Dependency maintenance MUST complete migration to the latest stable versions
of every in-scope dependency and tool, including new families.** Bare
`gzs-update-dependencies` is update mode. Review-only requires an explicit check,
assessment or no-changes request. Preserve the approved Python families,
product contracts, thresholds and evidenced exceptions in
`docs/baseline-policy.md#dependency-maintenance-means-completed-migration`.

## Work and verify

**Starter is the outer loop, SP is the inner loop, and gz-skills is supplemental.**
Starter frames objective, authorized scope, requirements and completion. Use
SP's `using-superpowers` for development within those boundaries, gz-skills
`gzs-router` for distinct supplemental engineering needs, and project-owned
skills for project operations. Confirm actual plugin discovery before invoking
upstream workflows. Read
`docs/architecture.md#outer-loop-inner-loop-and-supplemental-disciplines`.
Route routine maintenance and corrections through their owning workflows.
Use SP design for unresolved choices that would change what gets built. Follow
`docs/architecture.md#choose-the-workflow-that-owns-the-request`.
The starter owns the `gzlite` plugin that provides `gzl-update`, its helper, configuration,
provenance and policy. Keep generic workflows and skills upstream.

Use direct `git` and `gh` commands. Use Python for substantive processing through
`uv run --locked python`, honoring the exact managed pin and supported uv.
Follow SP verification-before-completion and
`docs/engineering/verification-policy.md`. Before planning commits, read
`docs/engineering/verification-policy.md#control-test-cost-and-repetition` and
check what the project's hooks and final gate run. For bounded dependency
updates, verify the locks, synced versions and affected consumers under
`docs/engineering/verification-policy.md#verify-dependency-and-tool-updates`.
Use affected tests or a small smoke selection for routine local work. Reuse
matching results across hooks, CI and closeout. Exact-commit CI owns routine
integration when configured. Run the full local gate once on the settled
candidate when first adoption, release acceptance or broad impact requires it.
Add tests for meaningful defects at the owning seam. Record decisions and
results once in existing records. Link to them from handoffs and follow
`docs/engineering/verification-policy.md#record-decisions-and-evidence-once`
when deciding whether a separate artifact is needed.

## Documentation

**Documentation is part of the change, in both lanes.** A change to a command,
option, exit code, setting, output or public name changes its documentation in
the same commit or pull request. Do not defer it to a follow-up. Before writing
or changing one, read `docs/engineering/documentation.md` in the reviewed starter.

- Give every command a manpage in `docs/manpages/`, named after its words, such as
  `report-build.md`, with Usage, Description, Options, Exit codes, Examples and
  See also. List it in `docs/manpages/index.md`. Move or delete it with its command.
- Make `--help` stand alone: what the command does, its usage, every option in
  at most 80 characters and at least one example. Offer `--json` on reports.
- Document each public Python name, each operator setting and each task that
  takes several steps. Keep the project's existing home for each fact.
- Run every example and copy its output from that run, using invented data.
  State limits and anything not tried on the page itself.
- Compare the manpages with the program in the routine unittest suite, in both
  directions. Fail on a missing manpage, option, example or index entry and on
  a manpage without a command. Prove the check with deliberate failures.

Apply this to each command that is added or changed. At adoption or the next
reconciliation, inventory and write the missing manpages. Report the remainder
as an open requirement with an owner and a revisit date. A command without its
manpage is unfinished: report it before claiming the change complete.

## Roadmap, release scope and changelog

Use `ROADMAP.md` for future outcomes and deliberate deferrals. Use Now, Next
and Later or the project's equivalent horizons. Link selected outcomes to
their scope and acceptance, and name prerequisites that constrain their order.
Use the existing backlog for tasks, release scope for version commitments,
and work or evidence records for implementation and verification. At release
selection and publication, review priorities and remove or archive shipped
outcomes using release evidence. Keep unfinished outcomes visible.

Add verified, committed changes to `CHANGELOG.md` as part of publication.
Use the applicable headings Added, Changed, Deprecated, Removed, Fixed and
Security. Keep draft notes in the release record. For existing projects,
reconcile mixed entries with their owning records and verify publication
before treating an entry as shipped. Preserve historical provenance, project
owners and generated regions. Follow the reviewed starter's
`docs/versioning.md#roadmap-and-changelog` and use `templates/ROADMAP.md`
as an example for new or repaired roadmaps.

## Handoff and resume

These prompts apply to every adopter in both lanes. Use the project's existing
handoff owner and load `gz-skills:gzs-router` and `gz-skills:gzs-session-handoff`
from the selected gz-skills source.

- `handoff` or `handoff + git sync` authorizes both steps. Use the project's
  continuation record to save a fresh handoff and read it back. Then explicitly
  invoke `gz-skills:gzs-git-sync` in the same turn under the project's Git procedure.
  Run checks, commit, push and verify remote alignment and applicable CI.
  If sync is blocked, retain the handoff and report the blocker.
- `handoff only` ends after writing and reading back the fresh handoff locally.
- `resume` or `resume PATH` requests execution. Read the active or named
  handoff and its governing sources, recheck live state, and continue the
  authorized work until completion or a concrete blocker requires input.

When skills are unavailable, follow
`docs/engineering/verification-policy.md#handoff-and-resume` directly.
For a lite project that adopts the verified live continuation, use
`gzlite records resume` to inspect and `gzlite records handoff` to save.
Resolve selection, stale revision or recovery errors at the live record.
See `docs/adoption-workflow.md#select-the-live-lite-continuation`.

## Adoption, decisions and native scope

This starter supports Python only, in both lite and heavy lanes. At adoption,
select an explicit lane through the pinned gz-skills setup workflow. Missing
or null selection leaves adoption incomplete. Both lanes require the same
applicable Python baseline, SemVer, major-release PRDs and adoption/release
analysis. Follow `docs/adoption-0.5.md` for greenfield adoption, brownfield
first adoption, structural backport or upgrades. Backplane owns requirements tracking, labeling,
release/backlog monitoring, handoffs and lane definitions. Read
https://github.com/tvproductions/superpowers-backplane/blob/main/docs/superpowers-backplane/modes.md
when selecting a lane. Heavy targets SP, Backplane and gz-skills. Keep Backplane
disabled pending readiness and explicit adoption, report that gap, and preserve
existing planning and handoff authority without creating a ledger or gzkit
lifecycle.

Write an ADR only for an architecture decision that meets the gz-skills rule in
the [identified ADR policy](https://github.com/tvproductions/gzlite/blob/a998c92cf9d7939a66c45466be0aaefe2c99e5ff/docs/engineering/architectural-decisions.md). Record everything
else in its own home. An approved requirement, criterion or plan does not
wait for an ADR. The project's other approvals still apply. Only work that
depends on an unapproved architecture decision waits for separate explicit human
approval of its exact edition. Keep the project's ADR collection, approval
evidence and edition history. Preserve the policy's
[immutable canonical source](https://github.com/tvproductions/gzlite/blob/a998c92cf9d7939a66c45466be0aaefe2c99e5ff/docs/engineering/architectural-decisions.md) and the version, full
SHA, content hash and link/local choice in `.gzlite/bundle.lock.json`.
Honor the working copy, preserve local adaptations and report source conflicts.
Use the selected gz-skills `gzs-architectural-decisions` procedure only after
verifying its source and actual discovery. Follow
`docs/adoption.md#architectural-decision-policy-access` during ADR policy
adoption or reconciliation.

Install and activate only at repository/project scope. Keep installation,
version updates and activation separate. Preserve user defaults and installs,
suppress inherited duplicates in project config, and report unsupported scope
without broadening activation. A shared cache grants no activation authority.
Before adoption, brownfield repair or updates, follow
`docs/adoption.md#repository-owned-installation-and-brownfield-repair` and
`docs/adoption.md#updates-and-rollback`. Preview, review and apply `localize` for
activation repair. Use `configure --host` for full adoption. Verify installed
revisions and enablement separately, including the outside-project control.
Codex CLI 0.166.0 `plugin add` enables user-wide. Do not use it for project
installation, updates or reinstalls. For OpenCode 2.2.0 project
commands, use the reviewed starter's `uv run --locked gzlite run-opencode
--project <root> -- <native arguments>` to make the packaged `gzl-update`
available. Read `docs/adoption.md#opencode` for scope and discovery checks.

For an opt-in Antigravity CLI pilot, follow `docs/adoption.md#antigravity-cli-workspace`
in the reviewed starter. Stage the lock's exact Superpowers and gz-skills
revisions in a separate checkout and verify their effective sources there.
Use the normal development checkout for commits, hooks and `gzlite verify`.

For opt-in Muse Code workspace discovery, follow
`docs/adoption.md#muse-code-workspace` in the reviewed starter. Select the
repository root as the workspace and verify project-owned rules and flat
skills with per-run trust. Check effective sources in each host that reads
the shared `.agents/skills/` directory.

At startup and after Git integration, check Codex source drift even when
older skills load. If `.codex/config.source.toml` exists, run
`gzlite codex-activation --project ROOT` from a trusted independent install.
Before the first conversion pull, save the verified prior binding on each
checkout using the reviewed starter's
`docs/adoption.md#checkout-local-codex-activation` procedure. Follow it for
bootstrap, separate authorized activation and recovery without skills.
Keep status and recovery accessible. Report drift and defer work requiring
the new selection until fresh discovery verifies it.

## Python baseline and configuration

If the whole project has no runtime settings, record that finding and declare
`runtime_settings = "none"` in the root `[tool.gzlite.verify]` table. Omit
`settings_check`, `settings_file` and `settings_package`. Confirm that
`gzl runtime-settings verify --project .` reports `settings not applicable`.
Run the full project test gate. Remove the declaration when adding the first
setting. A project receiving validated settings from a host still has settings.
See `docs/project-configuration.md#projects-without-runtime-settings` and ADR-0022.

**Configuring projects in both lanes MUST use Pydantic Settings at the owning
Python boundary and load a real `settings.json`.** Declare and lock `pydantic-settings`
in the configuring package. Declare the actual `module:callable` loader as
`tool.gzlite.verify.settings_check` when implementation begins. Run
`uv run --locked gzl runtime-settings verify --project .` in the existing test
workflow or use `gzl verify`, which includes the same gate. A missing or invalid
file blocks verification even before implementation.
Document source precedence and validate operator inputs before application
effects. Pass typed values to consumers and keep existing project, release, tool
and host records authoritative. Exercise precedence, invalid input, redaction
and installed behavior before adoption or release acceptance. Follow
`docs/project-configuration.md#required-typed-settings-boundary` and
`docs/decisions/ADR-0021-001-enforce-python-settings-conformance.md`.
The `gzl` and `gzlite` entry points are synonyms.

Use only Astral `python-build-standalone` CPython for project-selected Python
runtimes. Set `python-preference = "only-managed"` under `[tool.uv]` and verify
the download source and executing interpreter. Use Python N-1 (currently
3.14.x) or standalone 3.12.x for XPPython3. Verify the latest compatible patch
against official sources at setup/adoption, release preparation and maintenance.
Pin it exactly in `.python-version` and CI. Test the host-owned XPPython3
embedded runtime separately. Follow `docs/baseline-policy.md#python-distribution`
and `docs/baseline-policy.md#allowed-python-families`. Keep uv compatibility
minimum-only, record CI's exact tested uv separately, and let supported callers
use their actual version with recorded provenance. Keep exact package/backend
locks and the Python pin independent of the uv executable floor. Follow
`docs/baseline-policy.md#uv-executable-compatibility`.

For Python work read `docs/engineering/python.md`. Meet
`docs/engineering/astral-alignment.md` and complete
`docs/engineering/astral-acceptance.md` at adoption and affected reconciliation,
using its worked migrations. Use `src/` packaging, uv_build for pure Python,
installed imports, entry points for CLI apps and `py.typed` for typed libraries.
Centralize shared settings in root `pyproject.toml`, commit `uv.lock` and ignore
`.venv`. For multi-package work, apply
`docs/engineering/astral-alignment.md#workspaces` before changing workspace
structure. Use one root lock/environment and explicit member edges. Require an
explicit boundary for independent host/runtime environments. Reconcile
nonconforming layout and settings while preserving behavior, data and authorities.
Configuration-only work reports remaining refactoring. Verify effective
configuration, tool/runtime provenance, exact environments, and source-independent
builds and clean installed behavior. Record configuration, Python acceptance
and native discovery separately. Evidenced departures need an owner and revisit.

Apply `docs/engineering/naming-and-layout.md` in both Python adopter lanes.
Enable stable Ruff `N` alongside the existing selection in root `pyproject.toml`
and run ty for the selected Python family. Keep standalone projects standalone.
For applicable pure-Python workspaces, use a packaged root, one root lock and
`applications/` or `libraries/` role folders with member folder names matching
their distribution names. Reject invalid member paths and normalized distribution
name collisions through the project's routine unittest entry point.

Through that same entry point, verify each distribution's direct runtime
declarations in its own `[project.dependencies]`, including the root and imports
under `TYPE_CHECKING`. Fail missing declarations, ambiguous import ownership and
incomplete scans. Optional and development groups do not satisfy direct runtime
declarations. Inventory dynamic imports and exercise their reachable paths.
Record passing and deliberate-failure controls and clean installed-artifact
results in `docs/engineering/astral-acceptance.md`'s project-owned record.
Apply at new adoption and reconcile when existing adopters take this policy.
Preserve public contracts, settings and project authorities. Resolve gaps or
record an evidenced compatibility exception before claiming strict acceptance.

At adoption and when defining or changing a product's deployment or
configuration boundary, apply ADR-0002, `docs/project-configuration.md` and
`docs/engineering/application-foundations.md` in both lanes. Identify the
deployment unit, configuration owner/location, schema, selection/overrides,
permissions, upgrade preservation and any consuming application/host. Use
`settings.json` for operator-managed runtime settings, keep packaging/tool
settings in `pyproject.toml` and pass validated values to domain code. Reject
supplied or resolved paths containing spaces before reading content or writing.
Preserve data and settings during migration and verify actual consumer behavior.
For architectural warnings or naming/layout advice, read
`docs/engineering/application-foundations.md#warnings-and-informed-departures`
and `docs/engineering/naming-and-layout.md`. Record informed departures once,
preserving mandatory requirements and approved ADRs.

Keep routine hooks limited to locked Ruff check/format, ty and unittest through
pre-commit. Pin `unittest-parallel` in the root development dependencies and run
full suites with its process runner. Verify discovery and failure propagation
under `docs/engineering/verification-policy.md#control-test-cost-and-repetition`.
Use `docs/engineering/verification-policy.md#bootstrap-and-implementation-verification-for-adopters`
for the fixed adopter hook and automatic first-source transition. Keep existing
coverage and workspace or embedded-host gates. Never use pytest. Run applicable deeper analyses, including C901,
at adoption, release acceptance and on demand outside routine hooks/CI. Follow
`docs/engineering/python.md#adoptionrelease-analysis-and-on-demand-hygiene` for
the adopter minimum and `docs/engineering/python.md#adopter-class-cohesion-requirement`
for project-owned cohesion pins, runtime proofs and reporting. A required
missing, failed or stale result blocks strict acceptance. Apply
`docs/engineering/cognitive-integration.md#starter-wide-qualification-deferral`.
Record **DEFERRED / measurement UNKNOWN**, retain ceiling 15 and all other checks,
and report conditional acceptance. Missing shared-engine delivery alone neither
blocks progress nor requires an adopter waiver. Revisit at release preparation
and candidate delivery. End the deferral only after independent qualification
and measurement for the actual consumer. Keep Complexipy for defect reproduction.

At adoption, Python-family changes, design, review and scoped maintenance, use
versioned official documentation and
`docs/engineering/python.md#version-aware-design` to assess idioms, stdlib changes
and deprecations. Record concrete benefits, risks and adopt/defer decisions.
For pattern work, use `gzs-idiomatic-pattern-detect` and, after approval of a
simplification, `gzs-idiomatic-pattern-apply`. Use `gzs-cross-platform` for OS
seams. Follow the Python guidance in those skills and the bindings in
`docs/gz-skills-python.md`. Preserve the runtime policy, report missing or
conflicting evidence, and verify the actual host separately.

## Version and maintenance decisions

At requirements intake, planning and change closeout, execute
`docs/versioning.md#required-version-decision-procedure`. PRDs guide majors,
selected work and requirements drive minors, and compatible fixes drive patches.
Every major, including 1.0.0, requires a newly written PRD. Keep the existing
release-scope record and classify the complete pending scope. Derive routine
bumps, reuse a valid target and require a finite initial release. Keep metadata,
runtime, lock and changelog mirrors aligned. Missing required PRD, scope or
version evidence blocks the applicable claim. Report baseline → target,
governing work, compatibility, mirror agreement and publication state. Reserve
`0.0.0` for an unpublished bare scaffold. Set `0.1.0` as soon as original
implementation, tests, docs or configuration is added. Preserve published
versions and tags. Keep app, starter and upstream component versions independent.
Use `docs/versioning.md#classify-compatibility-within-the-selected-scope` for
increment rules and `docs/versioning.md#adopter-provenance-and-upgrades` when
reconciling an older lock or upgrading the starter. Use
`docs/versioning.md#ecosystem-policy-authority-and-consistency` for companion
policy alignment.

Before setup/adoption, release preparation, scoped upgrades or quarterly
maintenance, use `docs/adoption.md#maintaining-the-adopted-stack` and
`docs/baseline-policy.md#dependency-maintenance-means-completed-migration`.
Compare official releases across families, verify compatibility, preserve
project choices, and record exact provenance, rollout/rollback and discovery
evidence. Required stale or unknown freshness blocks adoption and release
acceptance. Keep retained older tools conditional with evidence, owner and
dated revisit. Use `gzs-update-dependencies` for maintenance and
`gzs-dependency-risk-audit` for risk review. For optional separate standard and
X-Plane scans or reviewed update PRs, follow
`docs/baseline-policy.md#scheduled-dependency-scanning`. Automatic merging,
publication and native installation require separate authority.
