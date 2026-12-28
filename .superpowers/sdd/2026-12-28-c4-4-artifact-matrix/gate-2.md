# Archive membership and downstream build parity

- **Child:** `C4.4`
- **Gate:** `2`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-28
- **Subject:** Archive membership and downstream build parity

The [archive record](verification.json) binds the clean checkout, retained
source archive and three wheel outputs. The source distribution contains
279 file members. Each wheel contains 149 file
members, including 144 runtime package files. The inventory includes
the canonical and native schemas, type marker and the full v1 manifest and
corpus. The two corpus mirrors matched the packaged bytes.

The distribution checker compared the wheel and source archive with the
tracked module and resource inventory. It verified the version, license,
entry point, metadata and wheel RECORD. No additional runtime requirements
or provider files appeared. The source archive also rebuilt outside the checkout.

All three wheel SHA-256 values matched. Each uncompressed file and its metadata
matched too. The [candidate receipt](gate-5.md) identifies the files and the
backend used for the downstream rebuild.
