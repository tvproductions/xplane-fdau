# Accept corroborating bindings for one measurement

- **Child:** `C3.5`
- **Gate:** `4`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-26
- **Subject:** Accept corroborating bindings for one measurement

Verified on `6fb63a33d1bfef14f4283fcd2343cd316f64c3b6`. The [verification manifest](verification.json) records
the source tree, technical inputs, wheel and source archive. Offline hygiene
passed 1022 cases. External Python 3.12.16 installed smoke passed on the retained wheel.

The [corroborating binding case](../../../tests/test_frame_validation.py)
supplies two independently pinned compatible definitions for a single
measurement at equal sample sequence. Both resolve against the supplied
catalogs. The positive pair passes, its reverse fails at the second sample,
and a second UUID for the same measurement, binding and sequence fails at
`/samples/1/sequence`. This preserves distinct sources of corroboration
while enforcing unique sample keys.
