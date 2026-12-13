# Verify raw observation arrival order

- **Child:** `C3.4`
- **Gate:** `2`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-13
- **Subject:** Verify raw observation arrival order

Technical candidate `bfcf92cbe4342643d0fb2a6a33ae94d9fb854119`. The [verification manifest](verification.json) records
the exact technical inputs, artifact hashes and test results.

Two complete raw observations arrive in the deliberately descending sequence
and UUID order. Independently signed fixtures retain their member hashes and
round-trip without rearrangement. Swapping arrival order changes the frame
digest. Unreferenced arrival evidence is preserved.
