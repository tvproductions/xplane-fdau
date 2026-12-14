---
name: hygiene
description: Use when performing xplane-fdau cleanup, maintenance, lockfile checks, dependency chores, artifact-sensitive pre-handoff verification, or an offline repository hygiene pass.
---

# xplane-fdau Hygiene Adapter

`gzs-repository-hygiene` owns the portable repository-hygiene workflow. Inspect
the worktree first, then run the complete local project gate from the checkout
root:

```powershell
git status --short --branch
git diff --stat
git diff --cached --stat
uv run --offline --frozen --all-groups python .codex/skills/hygiene/scripts/hygiene.py
```

The outer uv invocation and every routine child command run offline. The script
checks normal and ignored Git status, `uv lock --check --offline`, and the strict
backlog audit. It runs `mkdocs build --strict` and calls `tools/quality.py check`
once for Ruff check, Ruff format --check, ty and unittest. See
`docs/engineering/python.md` for adoption and release acceptance.
Use full hygiene at stable closeout when package layout, shipped resource or
schema inventory, distribution metadata, lockfiles, build rules, or artifact
validation changes. It supplies the complete active-Python quality gate.
Ordinary source edits use the standalone quality gate once at closeout.
Documentation changes use a strict MkDocs build; governance changes use the
strict backlog audit as focused checks.

## Exact fast-forward verification

Use this only after the user selects local integration and the clean, reviewed
branch has passed its complete gate. Record branch HEAD and the passing result.
On clean main, run `git merge --ff-only <temporary-branch>` without pulling;
confirm main HEAD equals the recorded branch HEAD and main is still clean.
Then reuse the branch's complete gate and any required artifact and installed-wheel
evidence for that revision. Keep the worktree and branch until these Git
checks pass. If the revision or validation inputs differ, or the evidence is
stale, investigate and run the applicable complete gate on the integrated
candidate.

## Artifact verification

The artifact phase creates one fresh external temporary directory. It builds
one wheel and sdist with `uv build --offline --no-sources`, checks both with
`twine check --strict`, and validates exact members and payloads with
`tools/release.py check-dist`. Normal and ignored Git status run again before
cleanup. Successful cleanup checks the created directory and parent identities
immediately before deleting that exact directory. On any artifact or final
status failure, the directory is preserved and its path is reported.

If installed-wheel proof is required by the change, the acceptance criteria,
or release scope, pass `--keep-artifacts` to the same hygiene command. Record
the artifact hashes from `tools/release.py check-dist` and use the retained
wheel with the `release` skill's isolated Python 3.12 smoke procedure.
Use `unittest` only.

## Dependency inquiry

For a specifically requested dependency freshness inquiry, run the explicit
network probe:

```powershell
uv run --frozen python .codex/skills/hygiene/scripts/hygiene.py --dependencies
```

For a complete project-managed dependency refresh, follow
`gzs-update-dependencies`; the opt-in command above is only an inquiry.

The explicit network-aware project refresh adapter is
`tools/dependency_refresh.py`: inspect `status --json`, then run
`apply --plan-sha256 <digest>` only for the reviewed scope under canonical
`gzs-update-dependencies`. Routine hygiene stays offline.

Git sync and release remain governed by their separate authorization and
release gates. Report commands, status, failures, preserved artifacts, skipped
checks, dependency drift, and changed-file scope.
