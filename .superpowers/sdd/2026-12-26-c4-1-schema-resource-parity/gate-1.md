# All five version-1 schema resources have exact IDs and family mappings

- **Child:** `C4.1`
- **Gate:** `1`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-26
- **Subject:** All five version-1 schema resources have exact IDs and family mappings

All five expected paths match the approved contract table. The installed probe checks exact schema IDs, family URIs, dialect and both required field declarations. The version must be the integer 1. The focused test independently pins the table. The required-field test exposed 40 false acceptances before the correction. Integer-like floats and booleans fail the version check.

The [verification manifest](verification.json) identifies candidate `dbf1de0dcde3a3e6299e410a3b6c1985b2959f83`, the retained artifacts and the Python 3.12.16 external check. Offline hygiene passed 1,027 tests. The [independent review](review.md) covers the code and the [approved plan](../../../docs/superpowers/plans/2026-12-26-c4-1-schema-resource-parity.md) identifies the focused checks.
