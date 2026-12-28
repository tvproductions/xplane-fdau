# Documentation distinguishes measurement/binding, observation/sample, FDAU/ARINC frames, and acquisition/operational quality

- **Child:** `C4.3`
- **Gate:** `2`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-27
- **Subject:** Documentation distinguishes measurement/binding, observation/sample, FDAU/ARINC frames, and acquisition/operational quality

The [API reference](../../../docs/reference/canonical-api.md) and [contract guide](../../../docs/reference/canonical-contracts.md) distinguish measurements from bindings, raw observations from samples, FDAU frames from ARINC frames and acquisition quality from operational quality. The executable example exercises the four public operations and compares both parameter encoders. Tests detect a broken import and a changed printed result. The 34 documentation and public API checks, strict MkDocs build and documentation quality check passed.

The [verification record](verification.json) covers `4994287bc2698bb0cd7ba2e867b604b549933d0a`.
