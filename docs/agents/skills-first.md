# Mandatory starter alignment

FDAU uses GZ Lite's heavy lane. The selected starter
version, full revision and independent component pins live in
`.gzlite/bundle.lock.json`. The project binds Codex to the matching versioned
marketplace in `.codex/config.toml`. Read `AGENTS-gzlite.MD` at session entry
and perform its bounded read-only freshness check.
Project domain authorities and the approved scope amendment remain binding.

The December 30, 2026 update selected GZ Lite 0.32.0 and gz-skills 0.17.1.
Superpowers stays at 7.1.0. Backplane 0.4.0 stays disabled pending host acceptance.
The starter saved the 0.31.1 lock under `.gzlite/migrated/freshen-6c3109f1c37d/`.
The December 24 migration preserved the earlier lock under
`.gzlite/migrated/.skills-first/`. The [November review](../reviews/2026-11-01-coordinated-refresh.md)
records the former 0.8.0 installation. Reconcile project-only activation through the
released helper, preserving user defaults. Do not use Codex `plugin add` as a
project update command because it enables plugins user-wide.

Heavy is an explicit selection in `.gz-skills/settings.json`. No requirements or
delivery state moves
out of BACKLOG/ROADMAP, and this adoption introduces no gzkit lifecycle.
Configuration, installation, actual discovery, Python engineering acceptance and
whole-stack readiness are distinct observations. The
[dated adoption record](../reviews/2026-10-25-strict-heavy-starter-adoption.md)
keeps their evidence and gaps. Required failed, unknown or stale evidence blocks
STRICT acceptance. A profile choice or a passing routine suite cannot close it.

Use the native manager to inspect marketplace/plugin identities and actual source
revisions. A fresh project session must discover the selected Superpowers and
gz-skills entry skills and the native `gzlite:gzl-update` skill. Keep old
sources disabled only in FDAU; preserve unrelated installations and user defaults.
The main checkout's old junction is rollback state until integration reconciles
it. Never recursively remove a junction target or edit a managed plugin cache.

Invoke `gzlite:gzl-update` for template review or an authorized migration. Its
mode follows the request: checking for updates does not authorize applying them.
Use canonical `gzs-update-dependencies` for tool maintenance and its project
adapter for the Python/uv surface. Independently inventory starter, Superpowers,
Backplane and gz-skills at adoption, scoped maintenance, quarterly on demand and
release acceptance. Compare released policy as well as versions; record dated
adopt/defer decisions and preserve application additions. No scheduled updater
is installed. A newer upstream component does not justify a private FDAU catalog.

The current library takes explicit inputs. The offline CLI reads an FDR
file and per-invocation options. Neither loads persistent operator settings
or receives validated settings from a host. The root verifier declaration
records this scope. Replace it with a real loader check when introducing the
first runtime setting. Tool configuration and FDR input documents have their
own owners.

The existing `fdr validate`, `fdr inspect` and `fdr to-geojson` commands
still need indexed manpages and an inventory check. The FDAU documentation
owner should revisit this at the next reconciliation, by March 30, 2027.
Apply the documentation rules to each changed command.

Product versions follow SemVer independently of template and plugin versions.
Every major release, including 1.0.0, requires a newly written and reviewed PRD in
FDAU planning authority, linked from the existing release/backlog record. Minor
releases collect coherent selected work and compatibility notes; patches preserve
compatibility. ROADMAP and BACKLOG define a release cadence tied to verified
backlog milestones. C4.4 gates the first contract-kernel release. G1 gates the
later full vertical-slice release. Git sync, integration, tagging and
publication retain their separate authorization gates.

The [Python engineering policy](../engineering/python.md) supplies executable
commands and measurement obligations. Historical plugin-only adoption evidence
remains historical; its original source selection no longer governs this branch.
