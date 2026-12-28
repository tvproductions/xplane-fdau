# C4.3 Public API and contract documentation closure

- **Governance:** active
- **Status:** approved
- **Date:** 2026-12-27
- **Decision owner:** Jeff / tvproductions
- **Roadmap epic:** `C4`
- **Roadmap children:** `C4.3`
- **Approval:** 2026-12-27 — Jeff / tvproductions, [approval exchange](../../reviews/2026-12-27-c4-3-api-approval.md)

## Approved amendment for C4.3

This amendment updates the [approved contract design](./2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#public-api-and-errors).
The four cross-family helpers belong to `xplane_fdau.canonical`.
Preserve the existing `xplane_fdau.contracts.canonical_bytes` behavior for current callers.
[ADR-0001](../../architecture/ADR-0001-002-canonical-operations.md)
records the approved dependency direction.

This amendment changes only the helper ownership rows, their package re-exports and the
addition of one public module to the package diagram. The parent still owns
the four signatures and the five v1 wire formats. The four backlog gates and
the additional dependency checks in `BACKLOG.md` apply. The first release
target remains the unpublished `0.1.0`. C4.4 owns the candidate matrix and
independent release review.

## 1. Public names and behavior

### Which import to use

Callers handling definitions, catalogs, records or a mix of contract families
use one import for all four operations.

```python
from xplane_fdau.canonical import (
    canonical_bytes,
    compute_content_hash,
    definition_ref,
    record_ref,
)
```

Existing code that encodes parameter objects or shared timing and value
models can keep importing `canonical_bytes` from `xplane_fdau.contracts` or
`xplane_fdau.contracts.canonical_json`. Both paths continue to refer to the
same existing function. The new module defines a distinct function with a
wider input range. It delegates every previously supported input to the
existing function. It must produce identical bytes for those inputs and
preserve the existing errors for malformed parameter objects.

This example runs from the repository root on the proposed implementation.
It uses a local C4.2 catalog and its first definition.

```python
from pathlib import Path

from xplane_fdau import canonical, contracts
from xplane_fdau.measurements import dumps_measurement_catalog_v1, loads_measurement_catalog_v1

fixture = Path("tests/fixtures/contracts/v1/canonical/measurement_catalog.json")
catalog = loads_measurement_catalog_v1(fixture.read_bytes())
assert canonical.canonical_bytes({}) == contracts.canonical_bytes({}) == b"{}\n"
definition = catalog.definitions[0]
assert canonical.definition_ref(definition).definition_hash == definition.content_hash
assert canonical.canonical_bytes(catalog) == dumps_measurement_catalog_v1(catalog)
```

The same catalog passed to `contracts.canonical_bytes` still raises
`CanonicalJSONError` at the root. A caller who starts encoding whole models
can switch the import to `xplane_fdau.canonical` and keep existing calls.
The three new helpers belong exclusively to the new module.
Retain the existing family loaders, dumpers and validators.

### Compatibility tests

Pin both imports against the same C4.2 expectations. Test valid and invalid
parameter objects, the six timing and six value models supported today, and
a complete catalog. The narrow function must continue to reject the catalog.
The wider function must produce its published bytes. Preserve the existing
`contracts` error type, pointer and diagnostic for invalid parameter inputs.
Verify function identity across the two existing paths and distinct identity
for the wider function. Prove the three new helpers are absent from
`contracts`, `contracts.identity` and `contracts.canonical_json`.

### Exact export changes

Use the approved fourteen rows with these explicit changes as the test
inventory. The first two rows below replace the parent's corresponding
rows. The last row adds a standalone module.

| Module | Exact ordered `__all__` |
| --- | --- |
| `xplane_fdau.contracts.identity` | `AlgorithmRef`, `DefinitionRef`, `RecordRef` |
| `xplane_fdau.contracts.canonical_json` | `canonical_bytes` |
| `xplane_fdau.canonical` | `canonical_bytes`, `compute_content_hash`, `definition_ref`, `record_ref` |

For package re-exports, use the parent's row order and its name order within
each row, omitting the three new helpers from `contracts`. Check uniqueness
and object identity. Keep the C4.2 inventories of 36 contracts, 19 measurements,
18 bindings and 27 acquisition names. The existing module-level identity
inventory uses alphabetical order. Preserve the package's distinct order
of `DefinitionRef`, `RecordRef`, `AlgorithmRef`. Check these independently.
Keep the root `__all__` version-only. Importing a submodule can bind that
module on its parent. The four functions must stay off the root.

Keep the three absence checks on `contracts` in `tests/test_public_api.py`
as permanent ownership checks and add positive checks on the new module.
Preserve the inventory in `tests/test_canonical_json.py`, existing semantic
imports, schema and fixture exclusions and the native format and sink tests.
Check the defining module, exact signatures and resolved types. Test each
of the five import locations first in a fresh interpreter. Repeat the public
checks in the installed smoke test.

| Operation and owner | Exact accepted model types | Result |
| --- | --- | --- |
| `canonical.definition_ref` | `MeasurementDefinition`, `SourceBindingDefinition` | Build `DefinitionRef` with `definition_id` and `definition_revision` copied unchanged. Set `definition_hash` to the definition's `content_hash`. |
| `canonical.record_ref` | `RawObservation`, `MeasurementSample`, `MeasurementFrame` | Copy `observation_id`, `sample_id` or `frame_id` respectively into `record_id`. Copy `contract_family`, `schema_version` and `content_hash` exactly. |
| `canonical.compute_content_hash` | Both definitions, both catalogs and the three acquisition records | Return the validated model's lowercase `content_hash`. Verify it independently against the prescribed preimage for each of the seven types. |
| `canonical.canonical_bytes` | The 46 public structural models and existing data-only parameter objects | Return the canonical UTF-8 representation with exactly one final LF, as specified below. |

All four functions take one argument named `value`. Use the exact
parent signatures, including the input unions and return types. Resolve
annotations in the new module without adding imports to the lower packages. Catalogs
have semantic IDs and revisions. They qualify for hashing and cannot supply
the runtime UUID required by `record_ref`. Direct construction of a valid
`RecordRef` retains the existing five-family vocabulary.

Reject a wrong model type for either factory or the hash helper with
`ContractShapeError` at the root (empty pointer). Reject an unsupported
canonical root with `CanonicalJSONError` at the root. Preserve existing
nested parameter error paths and canonical error precedence. Check exact
type identity before reading a field. An arbitrary object, subclass,
lookalike dataclass, hostile metaclass or object with a misleading
`__class__` must fail without invoking its field access, equality, hashing
or serialization hooks. Keep the existing plain-dictionary parameter path.

Use explicit identity checks such as `type(value) is MeasurementDefinition`.
A dictionary keyed by the caller's type can execute a custom metaclass hash
before the lookup rejects the object. Include this case in the trap tests.

### Canonical bytes and hash inputs

| Input | Standalone bytes | Hash input |
| --- | --- | --- |
| Five complete family documents | Identical to the corresponding public v1 `dumps` output, including the root and nested hashes | Omit only the root `content_hash`. Retain all nested hashes and the final LF. |
| Two definition types | The complete entry as it appears in its catalog, including its own `content_hash` | Encode the containing catalog's `contract_family`, integer `schema_version` 1 and `definition` with only the entry's own hash removed. |
| Other 39 structural types | The existing nested wire value as a document, including variant tags and the same optional-field omissions. Preserve the quoted scalar form of `UtcInstant`. | Ineligible for self-hashing. |
| Standalone data-only parameter object | Preserve the existing identifier keys, scalar rules, depth limits, ordering and LF. An empty object is valid. | Ineligible for self-hashing. |

The 46 types are the public frozen dataclasses in the export table. They
comprise 20 in contracts, nine in measurements, eight in bindings and nine
in acquisition. Reject a standalone vocabulary member such as
`ValidityState.VALID`, its plain string, array roots, exceptions and class
objects. A vocabulary field inside an owned model retains its wire spelling.
Use the owning wire projection for each structural type, including identity
and provenance. Never expose the internal hash envelope as an entry serializer.

Pin a positive case per type and a negative case per excluded category.
For each of the five families check exact bytes against an independently
reviewed C4.2 canonical document. For each definition compare with the
complete entry from a golden catalog and independently rebuild the hash
envelope. Verify both references against literal pinned fields. Exercise a
changed nested hash, omitted optional fields, UTC precision, empty parameters
and rejection of fake models with traps that fail if called. A comparison
between two calls to the same projection cannot establish byte correctness.

Use the C4.2 canonical files in `tests/fixtures/contracts/v1/canonical/`.
The first two rows refer to the first definition in each catalog. The three
record rows use the top-level ID. Check each copied field against the fixture.

| File | Pinned identity | Entry bytes with LF | Hash envelope bytes with LF |
| --- | --- | ---: | ---: |
| `measurement_catalog.json` | `test.boolean`, revision 1 | 684 | 730 |
| `source_binding_catalog.json` | `test.binding`, revision 1 | 1115 | 1164 |
| `raw_observation.json` | UUID ending in `0001` | — | — |
| `measurement_sample.json` | UUID ending in `0008` | — | — |
| `measurement_frame.json` | UUID ending in `0009` | — | — |

Assert the complete UUID and bytes in tests. The lengths and suffixes help
a reviewer locate the vectors. For all five root hashes omit the single
root property in the golden bytes without reformatting numbers. Include
`real_vector.json` to catch a change in binary64 spelling.

## 2. Model ownership and dispatch

Keep each model, its construction checks and its wire projection in its
current semantic package. Keep the class's defining module, constructor,
annotations and source location intact. The new module imports each concrete
class and its existing projection using ordinary static imports. Only the
new module needs to know about all four packages.

For complete documents, call the corresponding versioned public byte dumper.
For entries and nested models, reuse their owning projections and the
existing document encoder. Use fixed exact-class branches. Delegate the
remaining ordinary parameter and previously supported model cases to the
existing contracts encoder. Preserve the parameter-only checks used by
algorithm references and binding validation. Keep every internal user of
the primitive encoder below the new module. Public helpers must operate
without simulator access, registration, plugins, reflection or caller hooks.

Use the first definition of a measurement catalog to check these boundaries.
Verify the public class is identical to the class in `measurements.models`,
its source is discoverable there, and its annotations resolve. Check byte
equality, the cached hash and all three copied reference fields. Reject
lookalikes before reading their properties. Demonstrate that the existing
hash test intercepts a fresh construction and observes zero recomputations
when reading an existing definition. Repeat the byte and reference checks
across the other eligible families.

## 3. Dependency evidence

Keep the existing whole-runtime static and dynamic import checks. Extend
`tests/test_runtime_import_boundary.py` to follow direct and transitive
package-local imports from every runtime module in the four packages and the new module,
including initializers, private modules and nested imports. Resolve module
paths relative to the importing file's actual package. Include aliases,
absolute imports, relative imports and re-exports. Traverse cycles once per
origin and report a concrete offending path.

| Starting package | Permitted other canonical packages |
| --- | --- |
| canonical | contracts, measurements, bindings and acquisition |
| contracts | none |
| measurements | contracts |
| bindings | contracts and measurement reference types |
| acquisition | contracts, measurements and bindings |

The four packages may never reach `canonical`, even through a helper,
package initializer or deferred import. A type-only edge also counts.
Keep the package root independent. In a fresh interpreter import each
semantic package alone and verify the new module stays unloaded. Import
`canonical` first in a separate process and exercise the same operations.
Include a failing core-to-canonical re-export and a passing canonical-to-model
import. Extend the import-linter coverage to the new module.

Every row also excludes paths to formats, sinks and CLI. Keep host, provider,
network and third-party prohibitions across the entire runtime. Require a
nonempty scan for each package. Exercise the checker with synthetic sources
that include a direct measurements-to-acquisition import, contracts reaching
measurements through a helper, and a canonical package reaching each forbidden
adapter via a re-export. Include a valid inward chain and a harmless cycle.
The baseline scan misses the measurements edge and the indirect adapter
edge. Require both diagnostics from the revised checks.
Run the repository Import Linter checks as an independent check of adapter paths.

## 4. Documentation and compatibility evidence

Give README readers a short worked example and links to the MkDocs overview
and API reference. Add both pages to navigation. Explain when to keep
the existing import and when to switch. Show the import location, exact call
and expected result for each helper. Link the family-specific
I/O, validation, error and schema references. Update the catalog and definition
guides that currently defer the helpers to C4.3. Replace the temporary
C4.3 wording check in `tests/test_documentation.py` with a check that the
published example actually imports and calls the helpers. Use a synthetic example
that builds a definition reference, pins an observation, compares canonical
bytes with a v1 dump and checks a model hash. Run the published example with
`unittest` using documented public imports and locally available inputs.

The overview must explain these six distinctions with a concrete consequence
for the reader:

- A measurement defines meaning. A binding specifies a source,
  such as an X-Plane DataRef, and how to interpret its values.
- An observation preserves raw evidence. A sample carries a normalized or
  derived result with lineage.
- An FDAU frame groups related evidence. ARINC framing depends on an edition
  and a recording format.
- Acquisition validity and quality describe evidence. Operational findings
  require a separate analysis policy.
- Canonical records provide evidence. An archive adds recording, recovery
  and replay.
- Generic contract semantics support future profiles. ARINC conformance needs
  an edition-specific implementation and evidence.

Check rendered links, navigation and executable examples and review all six
explanations against the models. Preserve native FDR API ownership, reference
and usage pages, CLI behavior and existing regression tests. Verify the
native surfaces against the integrated C4.2 baseline and build MkDocs strictly.

## Acceptance criteria

### C4.3 — Public API and contract documentation closure

1. **Exports.** Exact module and package inventories, identity, signatures,
   byte vectors, hash preimages, reference fields and rejection controls pass
   from source. Exercise the shared surface from the installed wheel.
2. **Documentation.** Run the public examples, check navigation and links,
   build the site strictly and record the six distinctions in review.
3. **Native FDR.** Compare native API and documentation against the baseline
   and run the native regression suite.
4. **Runtime boundaries.** Demonstrate the failing synthetic edges and passing
   owned imports. Check cold starts and paths involving the new module.

Use focused `unittest` checks during implementation. Changes to the shipped
module inventory require the offline hygiene gate and Python 3.12 installed
proof using its validated wheel. Reconcile the inventoried modules with
`tools/installed_smoke.py`. Record independent review and evidence for each
gate before advancing the backlog.
