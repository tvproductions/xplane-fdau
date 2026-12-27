# Schema inventory rejects missing, duplicate, or unrecognized families

- **Child:** `C4.1`
- **Gate:** `3`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-26
- **Subject:** Schema inventory rejects missing, duplicate, or unrecognized families

Reverse order succeeded. Omitting each record, replaying the same entry twice, moving a family to the wrong name, swapping two entries and adding an unknown family all failed with resource context. The inventory checks each entry before adding its filename to the seen set. Independent review also rejected 125 invalid inventories.

The [verification manifest](verification.json) identifies candidate `dbf1de0dcde3a3e6299e410a3b6c1985b2959f83`, the retained artifacts and the Python 3.12.16 external check. Offline hygiene passed 1,027 tests. The [independent review](review.md) covers the code and the [approved plan](../../../docs/superpowers/plans/2026-12-26-c4-1-schema-resource-parity.md) identifies the focused checks.
