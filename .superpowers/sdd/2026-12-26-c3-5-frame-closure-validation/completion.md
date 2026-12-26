# C3.5 completed frame closure and validation

- **Child:** `C3.5`
- **Gate:** —
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-26
- **Subject:** C3.5 completed frame closure and validation

The [approved plan](../../../docs/superpowers/plans/2026-12-26-c3-5-frame-closure-validation.md) delivers
`validate_frame` through both acquisition entry points. The validator checks
membership and scope, enforces the frame acquisition instant, resolves
observation pins and sample derivations against the supplied catalogs and
validates every receipt in arrival order. The shipped validator uses the
standard library and the existing version-1 records.

The three implementation commits passed their focused tests and static
checks. Each run included a failing case before the corresponding change.

| Task | First failure | Focused green |
| --- | --- | --- |
| Membership and closure | Missing validator and export, 9 failures in 35 cases | 103 cases |
| Timing | Late, unanchored and out-of-domain receipts accepted, 5 failures in 6 cases | 81 cases |
| Installed behavior | Sentinel expected two validation calls and saw zero | 76 cases |

The focused suites overlap. Each task passed Ruff lint, formatting and ty.
The frame validator indexes forward references before its per-sample pass.
A stale observation pin in an earlier sample takes precedence over later
scope, identity and arrival conflicts. A referenced one-third-nanosecond
difference fails at its sample pin. An unreferenced earlier tick is accepted.

The four gate records carry delivery evidence for C3.5. C4.1 through C4.4
remain in the first `0.1.0` bundle.
