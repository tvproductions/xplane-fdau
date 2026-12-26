# Reject noncanonical frame sample order

- **Child:** `C3.5`
- **Gate:** `2`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-26
- **Subject:** Reject noncanonical frame sample order

Verified on `6fb63a33d1bfef14f4283fcd2343cd316f64c3b6`. The [verification manifest](verification.json) records
the source tree, technical inputs, wheel and source archive. Offline hygiene
passed 1022 cases. External Python 3.12.16 installed smoke passed on the retained wheel.

The reversed corroborating pair fails at `/samples/1`. The C3.4
[constructor](../../../tests/test_measurement_frame.py) and
[loader](../../../tests/test_measurement_frame_io.py) regressions also
exercise descending semantic order with a recomputed frame hash.
Closure validation walks the canonical samples at their supplied indices.
It preserves unused arrival evidence in the original order and retains the
original tuples and canonical bytes. The [frame validation cases](../../../tests/test_frame_validation.py)
exercise noncontiguous counters and a descending observation UUID pair.
