# Verify sample order and frame-local observation references

- **Child:** `C3.4`
- **Gate:** `3`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-13
- **Subject:** Verify sample order and frame-local observation references

Technical candidate `bfcf92cbe4342643d0fb2a6a33ae94d9fb854119`. The [verification manifest](verification.json) records
the exact technical inputs, artifact hashes and test results.

Constructor and loader checks reject descending sample keys and inline raw
lineage. Each reference UUID must occur in the embedded observation array.
The review correction preserves diagnostic precedence when lineage and a later
sample field both fail. Exact pin resolution and uniqueness are C3.5 work.
