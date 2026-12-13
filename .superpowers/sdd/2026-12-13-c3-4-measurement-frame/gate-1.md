# Verify measurement frame round trips

- **Child:** `C3.4`
- **Gate:** `1`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-13
- **Subject:** Verify measurement frame round trips

Technical candidate `bfcf92cbe4342643d0fb2a6a33ae94d9fb854119`. The [verification manifest](verification.json) records
the exact technical inputs, artifact hashes and test results.

The frozen frame preserves identity, producer, session, stream, epoch,
reading, optional UTC and exact anchor, samples, observations and limitations.
Source checks exercise the anchored case and the empty, unanchored acquisition
instant. The four versioned I/O functions retain caller-owned streams.
