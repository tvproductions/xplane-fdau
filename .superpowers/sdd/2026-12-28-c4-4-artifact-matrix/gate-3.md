# Three Windows and two Linux installations passed

- **Child:** `C4.4`
- **Gate:** `3`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-28
- **Subject:** Three Windows and two Linux installations passed

The Windows host built all three wheels. The Linux host used copies of the
direct and rebuilt files after checking their SHA-256 values. The
[install records](verification.json) identify the environment-local interpreter,
package, manifest and console path for each cell.

| Wheel origin | Windows x64 | Linux x86-64 under WSL2 |
| --- | --- | --- |
| Retained hygiene wheel | Passed | Outside the approved matrix |
| Direct checkout build | Passed | Passed |
| Rebuilt from retained sdist | Passed | Passed |

Each cell used CPython 3.12.16, a fresh external virtual environment, offline
installation without additional packages and an isolated interpreter. Every
package file matched the wheel. All 64 cases matched the ordered manifest.
Installed schema checks and native file validation passed, including validation
of rewritten output using the environment's console command.

The Windows case paths were distinct files. Linux ran both wheels with the
default installer behavior and shared storage for the equal canonical fixtures.
The manifest reader accepted both paths. This exercises the platform difference
that prompted [the original correction](../../../docs/superpowers/specs/2026-12-28-conformance-input-paths-design.md).

The first scratch copy of the Windows smoke script had an incorrect checkout
boundary. The script rejected the environment below its own parent directory.
The final Windows cells used the original script from a fresh external working
directory. The Linux cells used an identical script with its own workspace.
The checkout guard was active in every recorded run.
