# Verify frame schema and canonical integrity

- **Child:** `C3.4`
- **Gate:** `4`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-13
- **Subject:** Verify frame schema and canonical integrity

Technical candidate `bfcf92cbe4342643d0fb2a6a33ae94d9fb854119`. The [verification manifest](verification.json) records
the exact technical inputs, artifact hashes and test results.

The published and packaged Draft 2020-12 schema bytes match, and local
definitions retain the previous raw and sample shapes. Independent root and
member SHA-256 checks reject stale digests. The external Python 3.12.16 wheel
smoke verifies the installed schema, frame binary API and nested hash diagnostic.
