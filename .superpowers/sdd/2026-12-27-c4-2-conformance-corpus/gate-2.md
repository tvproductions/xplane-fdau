# Rejected cases pin expected error class and JSON property path

- **Child:** `C4.2`
- **Gate:** `2`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-27
- **Subject:** Rejected cases pin expected error class and JSON property path

Each of the 23 negative wires was passed to its family's public byte reader. Matching compared the concrete class and exact RFC 6901 pointer. The cases include root, escaped property keys, nested evidence and validation priority across repeated keys, numeric bounds, intermediate hashes and semantics.

| Error | Cases |
| --- | ---: |
| `ContractParseError` | 4 |
| `ContractShapeError` | 2 |
| `ContractValidationError` | 7 |
| `CanonicalJSONError` | 7 |
| `UnsupportedContractVersionError` | 1 |
| `ContractHashError` | 2 |

The subprocess and in-process controls rejected wrong class, wrong path, malformed manifest, out-of-order results, unreadable input and unexpected load success. The malformed-key regression checked that a decomposed key or surrogate cannot suppress a later result. The original pointer participates in comparison before the report uses a representable parent and diagnostic for out-of-domain text.

Offline hygiene passed all 1,056 tests on Python 3.12.16 at `3d2ab3775f70`. The [execution record](verification.json) identifies the reviewed inputs, source run, manifest, external installation, per-file digests, companion outcomes and archive pair. The [review receipt](review.md) covers findings and corrections against the [approved plan](../../../docs/superpowers/plans/2026-12-27-c4-2-conformance-corpus.md).
