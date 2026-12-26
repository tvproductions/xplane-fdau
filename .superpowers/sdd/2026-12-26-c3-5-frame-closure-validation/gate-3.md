# Verify frame scope, clocks and exact failure context

- **Child:** `C3.5`
- **Gate:** `3`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-26
- **Subject:** Verify frame scope, clocks and exact failure context

Verified on `6fb63a33d1bfef14f4283fcd2343cd316f64c3b6`. The [verification manifest](verification.json) records
the source tree, technical inputs, wheel and source archive. Offline hygiene
passed 1022 cases. External Python 3.12.16 installed smoke passed on the retained wheel.

[Member cases](../../../tests/test_frame_validation.py) exercise session,
stream and epoch fields individually on samples and unused arrivals. Frame
rules carry frame identity. Exact pin and age errors carry the sample identity
at its original array pointer. Two-fault cases check which record fails first
and repeat after the first defect is repaired.

[Timing cases](../../../tests/test_frame_timing.py) cover resolution conflicts,
Int64 extremes, foreign-domain anchors, closed UTC uncertainty intervals
touching at midnight, a one-nanosecond miss and both calendar ends. A
one-third-nanosecond tick preserves receipt order. Pinning that arrival as
the primary fails at the observation reference. A three-tick gap validates
with an exact age of one nanosecond.
