# Verify complete raw observation lineage

- **Child:** `C3.3`
- **Gate:** `1`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-13
- **Subject:** Verify complete raw observation lineage

Technical candidate `7392923469eb63c0af841a18b5449471bc9a5697`. Its [verification manifest](verification.json)
records the exact tree, technical inputs, and artifact hashes. The
[approved plan](../../../docs/superpowers/plans/2026-12-13-c3-3-sample-lineage-validation.md)
governs this receipt.

The inline and reference tests prove that every consumed observation matches its exact source and can be recovered from the supplied closure. They exercise the primary, required and optional dependencies, companions, and rejected missing, repeated or reordered inputs.
