# C3.4 independent review and disposition

- **Child:** `C3.4`
- **Gate:** —
- **Kind:** review
- **Result:** accepted
- **Date:** 2026-12-13
- **Subject:** C3.4 independent review and disposition

Technical candidate `bfcf92cbe4342643d0fb2a6a33ae94d9fb854119`. The [verification manifest](verification.json) records
the exact technical inputs, artifact hashes and test results.

The reviewer matched 16 input hashes against the complete technical snapshot,
passed 60 focused tests and tried 2,820 re-signed field mutations. The final
candidate retains the reviewed bytes apart from the two corrections and their
regressions. Review confirmed the C3.5 boundary, lexical integer/real handling,
schema mirror and installed smoke. No Critical findings remained.

- Three RED assertions reproduced two Important findings. Anchor reading and
  UTC mismatches now precede a later invalid uncertainty value. A missing local
  observation UUID now reports at the lineage reference before invalid
  derivation metadata. The corrected focused suite passed 67 tests.
- The depth test directly exercises the 32-container parameter boundary. The
  enclosing reader applies the shared 64-container bound. The narrower legal
  parameter path reaches its own bound first, so there is no separate
  shape-valid 64-container frame vector in this child.
