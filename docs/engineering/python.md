# FDAU Python engineering policy

The approved starter baseline requires strict applicable Astral alignment.
FDAU keeps the supported family `>=3.12,<3.13` under its core scope amendment;
`.python-version` selects the exact reviewed managed execution patch. Ruff and
ty target 3.12. This is the baseline's documented 3.12 lane, not evidence of an
embedded simulator runtime. The core remains pure Python and standard-library-only;
external simulator adapters prove their own host compatibility.

Select the latest stable host-compatible patch and tools within reviewed release
families using dated official evidence. Preserve exact uv/uv_build/tool pins and
the committed lock. Review family changes separately. Effective configuration,
executable origins, lock contents, installed metadata and source-independent
artifacts must agree; a locked command alone proves none of those observations.
All ty diagnostics are treated as errors.

The December 26, 2026 refresh keeps Python 3.12.16 and aligns uv and uv_build
at 0.14.0. CI uses the same interpreter and uv pins through setup-uv 10.4.2.
Ruff 0.17.8 retains the existing rule selection. With ty 1.5.0, the backlog
adapter's dynamic imports use the renamed `import-not-found` diagnostic.
Keep the exact Python pin aligned between `.python-version` and CI. Leave the
shared minor-version alias and embedded XPPython3 runtime to their owners.

Wily 1.25.0 constrains colorlog to 4.x, Plotly to 5.x and Radon to 5.1.x.
Radon in turn requires mando below 0.7. Retain the newest compatible versions
in the lock and recheck these bounds at the next tool refresh or sooner if
an advisory affects them. The FDAU maintainer owns that review.

## Local verification cadence

Batch related edits and run focused `unittest` for affected behavior. Use Ruff
and ty during editing where they help diagnose a change. Installed pre-commit
runs Ruff lint and format checks on staged Python files.

The full suite uses unittest-parallel 1.9.2 with four worker processes.
It groups tests by module to preserve shared fixtures and imports them from
the repository root. The coverage command uses the same suite and measures
branches and statements in `xplane_fdau` with a 40% floor.

Before integration, run the complete routine gate once on the reviewed source
or tooling candidate. It runs Ruff check, Ruff format --check, ty and unittest
in that order. CI and manual release readiness run security first. A failure
blocks artifact creation. Reproduce both workflow steps locally with

```powershell
uv sync --locked --all-groups
uv run --locked --all-groups python tools/quality.py security
uv run --locked --all-groups python tools/quality.py check
```

Security runs Bandit on the runtime package, scans tracked files for new
findings and audits the reviewed baseline. Each row needs an explicit
`is_secret: false` and a matching source location. Review the detector and
source before updating a decision. Push-triggered CI runs after GitHub
receives the commit.

Ruff selects E4/E7/E9/F/I/UP/B/SIM/RUF over runtime, tests, tools and project
adapters. For packaging inputs or artifact-validation changes, use offline
hygiene as the complete gate. It runs the same routine command and checks the
lock, backlog, docs and one fresh artifact pair. Use `--keep-artifacts` when
installed-wheel proof is needed so smoke tests can use the validated wheel.
For docs or governance edits alone, use the affected focused checks. On an
exact local fast-forward, confirm the verified revision and clean tree and
reuse the evidence.

The staged-file hook is an FDAU exception to the starter's four-check hook
cadence. C3.4 ran the full suite on three implementation commits and again
in offline hygiene. The complete suite now runs at candidate closeout and in
CI. The FDAU maintainer owns the exception and revisits it at the next starter
adoption review or if the candidate gate stops covering all four checks.

## Adoption and release acceptance

Deeper acceptance is required at adoption/release and on demand. Keep it outside
routine hooks and routine CI:

```powershell
uv run --locked --all-groups python tools/quality.py analysis --output analysis.json
uv run --locked --all-groups python tools/quality.py coverage
uv run --locked --all-groups python tools/quality.py vulnerabilities
uv run --locked --all-groups python tools/quality.py mutation --output mutation.json
```

Use new report paths; analysis and mutation preserve existing files. The offline
analysis command runs independent available dimensions even after findings.
Coverage, network audit and mutation are separate acceptance observations.
Do not commit generated reports/caches in the package; retain dated evidence
through the existing review authority.

| Dimension | Scope and interpretation |
| --- | --- |
| Cyclomatic complexity | Ruff C901, 20 per function, runtime/tests/tools/adapters |
| Function/module/project complexity | Native Lizard scores on original UTF-8 source; 20/10/5 ceilings; exact hashes, AST/function-discovery reconciliation, unrounded weighted aggregates; function-free modules have null values |
| Cognitive complexity | `gz-mindload` 0.2.0, ceiling 15 per function with no enclosing function. Measure runtime, tests, tools and project adapters on CPython 3.12. |
| Security | Bandit on runtime/tools/adapters and detect-secrets on tracked files; investigate actual findings without blanket ignores or baseline regeneration |
| Documentation | Interrogate runtime floor 40%, plus review of usefulness and correctness |
| Dead code | Vulture runtime/tests/tools/adapters, confidence 80%; trace consumers before deletion |
| Cohesion | Standalone cohesion runtime class scores, reviewed against actual responsibilities; no invented universal score floor |
| Coverage | Statement and branch measurement through unittest, retained 40% floor |
| Dependencies | deptry on shipped source against pyproject; exact hashed all-group lock export audited by pip-audit with no second resolver |
| Architecture | Real Import Linter forbidden direct/indirect edges: contracts cannot reach formats/sinks/CLI; formats cannot reach sinks/CLI; sinks cannot reach CLI; retained runtime import checks prohibit third-party, network and host imports |
| Mutation | Native Cosmic Ray on values, canonical JSON and identity validation; disposable source copy, verified import origin, green focused baseline, 30-second mutant timeout; review survivors and incomplete/abnormal execution |

The locked hygiene group supplies [gz-mindload 0.2.0](https://pypi.org/project/gz-mindload/0.2.0/).
Before scoring, the cognitive check runs the 42 GZ Lite 0.31.1 controls.
The [fixture notice](https://github.com/tvproductions/gzlite/blob/v0.31.1/NOTICE)
identifies their sources. FDAU expects a syntax error for the Python 3.14
template string on 3.12. The report records this local adaptation under
`cognitive.qualification.adaptation`. GZ Lite review is pending. Local
qualification and scoring supply evidence for review. STRICT acceptance
remains open pending that review and resolution of required findings.

Read `cognitive.violations` for paths, names, lines and scores above 15.
A score of 15 passes. Methods count individually. Nested definitions contribute
to the enclosing function. The analyzer reconciles names and lines against
the original syntax tree and records file hashes, engine identity and errors.
The analysis command returns 1 for findings and 2 for incomplete measurements
or tool errors. The highest exit code across independent checks wins.

An unsupported original definition is a measurement error. Preserve native
Lizard discovery gaps. Do not rewrite sound source only to accommodate parser
omissions, suppress required findings, raise limits or call configured tooling
executed acceptance. Xenon/Wily remain available as legacy diagnostic support
until the replacement proof is complete.

Assess relevant Python 3.12 idioms and deprecations during design, review and
scoped maintenance using versioned official documentation. The onboarding review
adopts annotation-only PEP 695 aliases where no runtime reflection consumes them,
clear tuple unpacking and equivalent context-manager composition. Existing tests
prove behavior and exception causes. Runtime-reflected aliases and host-specific
changes require their own consumer evidence; Python 3.13/3.14 features remain
outside the supported family. An interpreter upgrade does not establish code
currency. OS seams use explicit UTF-8, pathlib, closed temporary resources and
argument-vector subprocesses; Windows evidence does not establish macOS/Linux
execution.

For release acceptance, bind all applicable A01–A18 evidence to the actual
candidate and exact artifact hashes, including a wheel rebuilt from the sdist,
external installed behavior and the typed public surface. Changed inputs stale
their affected proof. Required FAIL/UNKNOWN/stale results or conditional exceptions
cannot establish STRICT compliance. Publication remains separately gated.
