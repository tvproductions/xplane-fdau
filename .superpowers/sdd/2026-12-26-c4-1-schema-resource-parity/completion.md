# C4.1 schema resource parity and version inventory

- **Child:** `C4.1`
- **Gate:** —
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-26
- **Subject:** C4.1 schema resource parity and version inventory

The [approved plan](../../../docs/superpowers/plans/2026-12-26-c4-1-schema-resource-parity.md) covers five version-1 schemas and the installed package boundary. The standalone smoke script uses the standard library. The change adds checks to tools and tests. Runtime modules and shipped data retain their original bytes.

| Task | First failure | Focused confirmation |
| --- | --- | --- |
| Family inventory | Missing check, then 40 required-field and type mutations passed incorrectly | 25 schema tests passed |
| Documentation parity | Missing byte-comparison helper | 26 schema tests passed including altered, missing, swapped and extra mirrors |
| Installed tree | The probe imported the unexpected provider during discovery. Three order cases failed and seven checks reported errors | 74 smoke and distribution tests passed, including fresh-process positive controls |

The focused schema runs overlap. Ruff lint, format verification and ty passed. The inventory checks exact URI mappings, integer constants and required declarations for every family. The smoke test examines relative paths and declared identities before importing runtime subpackages. Archive tests exercise omission and byte changes in all five resources and extra content in both distribution formats.

The gates require separate review, artifact and installed evidence. C4.2 through C4.4 remain in the first 0.1.0 bundle.
