# Verify contextual rejection of invalid lineage

- **Child:** `C3.3`
- **Gate:** `4`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-13
- **Subject:** Verify contextual rejection of invalid lineage

Technical candidate `7392923469eb63c0af841a18b5449471bc9a5697`. Its [verification manifest](verification.json)
records the exact tree, technical inputs, and artifact hashes. The
[approved plan](../../../docs/superpowers/plans/2026-12-13-c3-3-sample-lineage-validation.md)
governs this receipt.

Negative tests cover missing and stale pins, incompatible sources, contradictory clock declarations, and absent, inexact or mismatched age claims. They check the sample identity and precise paths. The installed smoke separately rejects a stale observation hash and a false age.
