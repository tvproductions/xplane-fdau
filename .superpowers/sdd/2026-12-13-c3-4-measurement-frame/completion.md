# C3.4 completed measurement frame record and schema

- **Child:** `C3.4`
- **Gate:** —
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-13
- **Subject:** C3.4 completed measurement frame record and schema

Technical candidate `bfcf92cbe4342643d0fb2a6a33ae94d9fb854119`. The [verification manifest](verification.json) records
the exact technical inputs, artifact hashes and test results.

The [approved plan](../../../docs/superpowers/plans/2026-12-13-c3-4-measurement-frame.md)
delivers the immutable version-1 frame, its four versioned I/O functions, and
the byte-identical published and packaged schemas. Samples retain canonical
order and references to frame-local observation UUIDs. Raw evidence retains
arrival order. C3.5 owns exact reference resolution, cross-record timing and
full closure.

The Windows Python 3.12.16 offline hygiene run passed 1007 unittest
cases, Ruff check and formatting, ty, strict MkDocs, strict backlog audit and
wheel/sdist checks in 480.465 seconds. A fresh external
wheel and sdist passed strict metadata and exact inventory checks. The wheel
passed installed smoke on Python 3.12.16 with no runtime requirements.

Medians in milliseconds over five calls after one warmup on Windows Python
3.12.16. Each case uses the listed number of samples and matching observations.

| Samples | Canonical bytes | Construct ms | Dump ms | Load ms |
| --- | --- | --- | --- | --- |
| 1 | 4280 | 0.873 | 0.602 | 4.271 |
| 32 | 100982 | 14.528 | 13.408 | 114.946 |
| 256 | 800174 | 121.019 | 113.871 | 863.874 |

The target remains the initial unpublished `0.1.0`; metadata, runtime, lock
metadata and changelog agree. M0, B1.1 and C1.1–C3.4 are verified when the four
receipts and review are recorded. C3.5 through C4.4 remain in the selected
release. Acquisition, replay and projection remain later bundles. C4.4,
applicable STRICT evidence and a separate publication decision govern release.
