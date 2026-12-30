# C4.4 artifact checks from December 28, 2026

The [matrix receipt](https://github.com/tvproductions/xplane-fdau/blob/984647d/.superpowers/sdd/2026-12-28-c4-4-artifact-matrix/verification.json)
records five SHA-256 digests in `external_check_digests`. Compare each file as
raw bytes. The four snapshots below have a `.txt` suffix to keep historical
code out of executable tooling. Three contain mixed line endings.

| Snapshot | Role in the review |
| --- | --- |
| [compare.py](compare.py.txt) | Compared the source distribution, package inventory and three wheel builds. |
| [probe.py](probe.py.txt) | Checked an isolated installation against the wheel, corpus and CLI. |
| [matrix-final.ps1](matrix-final.ps1.txt) | Ran the Windows installation checks on three build routes. |
| [linux-final.sh](linux-final.sh.txt) | Ran the Linux installation checks on two build routes. |

The fifth file is [tools/installed_smoke.py](https://github.com/tvproductions/xplane-fdau/blob/984647d/tools/installed_smoke.py)
at `984647d`. All five matched the recorded digests on December 30.
The scripts refer to the original checkout, artifact layout, offline caches
and local paths. The receipt identifies the candidate and host measurements.
