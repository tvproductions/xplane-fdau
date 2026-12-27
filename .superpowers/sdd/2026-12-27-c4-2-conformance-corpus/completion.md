# C4.2 conformance corpus and runner

- **Child:** `C4.2`
- **Gate:** —
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-27
- **Subject:** C4.2 conformance corpus and runner

The [approved plan](../../../docs/superpowers/plans/2026-12-27-c4-2-conformance-corpus.md) governs this child. The candidate includes 64 wire cases, a separate published table of 16 contextual checks and a standard-library runner. The fixture bytes include negative inputs and two pinned numeric arrays. Each of the five families has all three dispositions.

| Work | Initial failure | Confirmation |
| --- | --- | --- |
| Manifest | Module missing | Four focused tests passed including broken metadata, resource aliases and malformed payloads |
| Runner | Missing runner import | Fourteen runner, manifest and import tests passed |
| Answers | Missing manifest, boundary cases and companion | 77 focused tests passed including the numeric and timing controls |
| Distribution | Absent mirrors and installed inventory | 102 focused tests passed including archive and smoke checks |

The counts overlap. The reviewed real array exposed an invalid content hash when signed with the host JSON helper. Independent literal bytes and the signed sample control passed pinned preimage checks. The late unreferenced arrival fails on the second receipt and a stale primary pin takes precedence. All 16 published contextual expectations matched the validators. The source runner emitted 64 passing results in order. A preliminary wheel built from the sdist passed the artifact checker. Reviewed artifact and installed proof belong to the acceptance receipts.
