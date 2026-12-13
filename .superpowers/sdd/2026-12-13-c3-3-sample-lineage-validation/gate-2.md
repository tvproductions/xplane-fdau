# Verify ordered and acyclic derivation

- **Child:** `C3.3`
- **Gate:** `2`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-13
- **Subject:** Verify ordered and acyclic derivation

Technical candidate `7392923469eb63c0af841a18b5449471bc9a5697`. Its [verification manifest](verification.json)
records the exact tree, technical inputs, and artifact hashes. The
[approved plan](../../../docs/superpowers/plans/2026-12-13-c3-3-sample-lineage-validation.md)
governs this receipt.

Public closure tests verify ordered exact parent pins and succeeded parent normalization over real immutable samples. The deep chain starts at the leaf in canonical order. A recursive control hits the recursion limit. Shared parents pass and a controlled back edge reports its original ordinal.
