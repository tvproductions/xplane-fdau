# Boundary corpus covers numeric, Unicode, timing, ordering, lineage, and reference semantics

- **Child:** `C4.2`
- **Gate:** `4`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-27
- **Subject:** Boundary corpus covers numeric, Unicode, timing, ordering, lineage, and reference semantics

The corpus checks numeric tokens, Unicode normalization and escaping, monotonic and UTC readings, semantic ordering, evidence lineage and exact catalog and record references. The companion document lists the input identities, operation and expected result independently of Python. Each of the 16 canonical contextual records loaded, then produced the exact expected validator result using the associated linked catalogs. The same 16 IDs matched on the source tree and in the separate consumer process.

The second unreferenced observation at ticks 9 and 10 passed. Tick 11 failed at `/observations/1/timing/receipt_reading`. A deliberately stale primary reference won at `/samples/0/observation_lineage/0/observation_ref/content_hash` when both faults were present. The linked controls include foreign clocks with and without anchors, duplicate sequences, missing and stale parents and incorrect definition pins. The profile and all 16 observed outcomes are recorded separately from the ordered v1 wire results.

Offline hygiene passed all 1,056 tests on Python 3.12.16 at `3d2ab3775f70`. The [execution record](verification.json) identifies the reviewed inputs, source run, manifest, external installation, per-file digests, companion outcomes and archive pair. The [review receipt](review.md) covers findings and corrections against the [approved plan](../../../docs/superpowers/plans/2026-12-27-c4-2-conformance-corpus.md).
