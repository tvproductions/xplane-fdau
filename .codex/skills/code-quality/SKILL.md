---
name: code-quality
description: Use when changing xplane-fdau code or tooling, checking lint, formatting, types, tests, coverage, security, complexity, pre-commit, or CI-equivalent quality gates.
---

# xplane-fdau Quality Adapter

`gzs-quality-gate` owns the portable complete-verification workflow. This
project adapter supplies xplane-fdau's exact aggregate and focused commands so
local validation has the same order and scope as CI.

Batch related edits and check the affected behavior with focused `unittest`.
Use Ruff and ty where they help during implementation. Installed pre-commit
runs Ruff lint and format checks on staged Python files. Example commands follow.

```powershell
uv run --locked --all-groups python -m unittest tests.test_fdr_reader -q
uv run --locked --all-groups ruff check src/xplane_fdau tests tools .codex/skills
uv run --locked --all-groups ruff format --check src/xplane_fdau tests tools .codex/skills
uv run --locked --all-groups ty check
```

At stable closeout for source or executable tooling changes, run the complete
gate once on the reviewed Python 3.12 candidate:

```powershell
uv run --locked --all-groups python tools/quality.py check
```

Edits to existing source files use the standalone command at stable closeout.
When package layout, shipped resources, metadata, lockfiles, build rules, or
artifact validation changes, full offline hygiene invokes this same aggregate
once. Use the applicable focused checks for documentation or governance alone.
Use the smallest relevant standalone gate when diagnosing a failure:

```powershell
uv run python tools/quality.py lint
uv run python tools/quality.py format-check
uv run python tools/quality.py format
uv run python tools/quality.py typecheck
uv run python tools/quality.py test
uv run python tools/quality.py coverage
uv run python tools/quality.py security
uv run python tools/quality.py docs
uv run python tools/quality.py dead-code
uv run python tools/quality.py complexity
```

`check` runs only Ruff check, Ruff format --check, ty and unittest. Deeper
adoption/release analysis is mandatory and explicit, outside routine hooks/CI.
Read `docs/engineering/python.md` for scopes, ceilings, interpretation and
acceptance rules. Run `analysis --output <new-path>`, `coverage`,
`vulnerabilities`, and `mutation --output <new-path>` through `tools/quality.py`.
Read the gz-mindload qualification cases, discovery errors and functions
above 15 in the cognitive report. Keep the Python 3.12 template-string
adjustment visible pending GZ Lite review. Findings, missing measurements
and pending qualification review block STRICT acceptance. Preserve native
Lizard discovery errors and actual findings.

After an exact fast-forward of a reviewed branch with a passing complete gate,
verify main HEAD and its clean worktree, then reuse the recorded branch
evidence. Run the applicable gate if the revision or validation inputs differ
or the evidence is stale. Metrics and history inspection stay explicit and
nonblocking:

```powershell
uv run python tools/quality.py metrics
uv run python tools/quality.py wily
```

Use `unittest` only. Keep generated coverage, Wily, Ruff, and ty cache data out of commits. Update `.secrets.baseline` only after reviewing a deliberate scan-setting or finding change.
