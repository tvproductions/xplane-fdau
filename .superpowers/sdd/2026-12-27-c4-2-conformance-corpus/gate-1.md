# Manifest covers accepted, rejected, and canonical cases for every family

- **Child:** `C4.2`
- **Gate:** `1`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-27
- **Subject:** Manifest covers accepted, rejected, and canonical cases for every family

The independent family list and the manifest agree on every one of the 15 cells. The module runner returned status 0 and 64 exact passing identities in manifest order from both source and the independently installed wheel. Its isolated process used the wheel's manifest and resources. The three synchronized v1 trees contained 65 files each.

| Family | Accepted | Canonical | Rejected |
| --- | ---: | ---: | ---: |
| measurement-catalog | 1 | 2 | 2 |
| source-binding-catalog | 1 | 4 | 1 |
| raw-observation | 4 | 4 | 12 |
| measurement-sample | 3 | 3 | 2 |
| measurement-frame | 3 | 16 | 6 |

Mutation tests covered duplicate IDs and properties, illegal versions, mismatched dispositions, unexpected properties, unsafe paths and unknown family IDs. Invalid invocation and invalid metadata returned status 2 with empty stdout. Status 1 retained the ordered report for mismatched answers.

Offline hygiene passed all 1,056 tests on Python 3.12.16 at `3d2ab3775f70`. The [execution record](verification.json) identifies the reviewed inputs, source run, manifest, external installation, per-file digests, companion outcomes and archive pair. The [review receipt](review.md) covers findings and corrections against the [approved plan](../../../docs/superpowers/plans/2026-12-27-c4-2-conformance-corpus.md).
