# Packaged and documentation schema copies are byte-identical

- **Child:** `C4.1`
- **Gate:** `2`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-26
- **Subject:** Packaged and documentation schema copies are byte-identical

The source and documentation inventories matched. Appending an LF, deleting a mirror, adding matching unknown files and swapping two documentation resources each caused the expected failure. Each of the five installed files was read with the external interpreter and compared directly with both mirrors. The manifest records all five SHA-256 values. The separate native FDR mirror kept its own identity.

The [verification manifest](verification.json) identifies candidate `dbf1de0dcde3a3e6299e410a3b6c1985b2959f83`, the retained artifacts and the Python 3.12.16 external check. Offline hygiene passed 1,027 tests. The [independent review](review.md) covers the code and the [approved plan](../../../docs/superpowers/plans/2026-12-26-c4-1-schema-resource-parity.md) identifies the focused checks.
