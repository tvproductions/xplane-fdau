# Verify frame membership and record closure

- **Child:** `C3.5`
- **Gate:** `1`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-26
- **Subject:** Verify frame membership and record closure

Verified on `6fb63a33d1bfef14f4283fcd2343cd316f64c3b6`. The [verification manifest](verification.json) records
the source tree, technical inputs, wheel and source archive. Offline hygiene
passed 1022 cases. External Python 3.12.16 installed smoke passed on the retained wheel.

The frame membership tests exercise repeated sample IDs, duplicate semantic
keys, duplicated observations and observation order. Exact reference tests
reject stale observation and binding pins, missing parents and substituted
parent hashes. A forward reference resolves within the frame. Regenerating
the child pin reveals a stale catalog pin in its parent at the original index.

The installed smoke loads a two-sample closure and a wire-valid stale
observation reference. The first returns `None`. The second retains the
sample identity and the full `/samples/0/observation_lineage/0/observation_ref/content_hash`
pointer. The sentinel test detects unconditional success and incorrect context.

See [membership tests](../../../tests/test_frame_validation.py),
[installed checks](../../../tools/installed_smoke.py) and the [review](review.md).
