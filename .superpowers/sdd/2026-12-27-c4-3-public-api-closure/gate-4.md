# Runtime import-boundary tests reject providers, hosts, networks, and third-party imports

- **Child:** `C4.3`
- **Gate:** `4`
- **Kind:** verification
- **Result:** passed
- **Date:** 2026-12-27
- **Subject:** Runtime import-boundary tests reject providers, hosts, networks, and third-party imports

Import Linter kept all four contracts. In a separate fixture the real analyzer rejected 22 forbidden pairs directly and through a bridge. The runtime tests exercise host, provider, network and third-party imports and direct and transitive paths to formats, sinks and CLI. They identify private re-exports, nested imports, cycles and forbidden inward access to the outer operations. The five fresh interpreter orders passed in source and in the isolated wheel.

[ADR-0001](../../../docs/architecture/ADR-0001-002-canonical-operations.md) places the operations above all model packages. The binding models refer to measurement types. Before this work, bindings also used the following measurement imports. The name-level control permits these shared dependencies and rejects additions.

```python
_BINDING_IMPORTS = {
    "measurements.models": {"ApplicabilitySelector", "MeasurementCatalog", "MeasurementDefinition"},
    "measurements._definition_io": {"_domain_tree", "_duplicates", "_plain"},
    "measurements._definition_validation": {"_definition_collection", "_fields", "_null", "_required", "_text_field", "_validate_authority_fields"},
}
```

The private imports support field checks and wire conversion. They predate the ADR and exceed its shorthand description of measurement references. Keeping those implementations in place preserves the approved family ownership and avoids changing validation during API closure. The C4.2 and C4.3 family implementations are identical.

The [verification record](verification.json) covers `4994287bc2698bb0cd7ba2e867b604b549933d0a`.
