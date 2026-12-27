# C4.3 Public API and contract documentation closure

- **Governance:** active
- **Status:** draft
- **Date:** 2026-12-27
- **Decision owner:** Jeff / tvproductions
- **Roadmap epic:** `C4`
- **Roadmap children:** `C4.3`
- **Approval:** —

## Scope of the review

This draft supplements the [approved contract design](./2026-08-09-xplane-fdau-canonical-measurement-contracts-design.md#public-api-and-errors)
for C4.3. The parent owns the version 1 wire formats, signatures and export
table. `BACKLOG.md` owns the four gates and the additional dependency
checks for C4.3. This draft requires review before implementation.

C4.3 completes the Python interface to existing values. The five families,
their schema versions, canonical bytes, hash rules and existing validators
stay stable. The selected first release is the unpublished `0.1.0`. C4.4
owns the candidate matrix and independent release review.

## 1. Public names and behavior

Use the parent's fourteen module rows as the independent test inventory.
Check each module's exact names, then each package's ordered concatenation
in row order, uniqueness and object identity. Assert the defining module and
package return the same object for each name. Preserve existing semantic
import paths and the version-only root. Package initialization may bind
submodules. The export list and the absence of leaked contract symbols at the
root are separate assertions.

At the C4.2 baseline, `contracts` exports 36 of 39 names. The other package
inventories match (19 measurements, 18 bindings, 27 acquisition). Replace
the temporary absence checks for the three functions below in
`tests/test_public_api.py` and update the closed inventory in
`tests/test_canonical_json.py`. Retain the exclusions for foreign models,
generic loaders, schemas and fixtures. Keep tests for native format and sink
ownership. Check the same imports in fresh interpreters, starting with each of the
four packages in turn. Repeat the public checks in the installed smoke test.

| Operation and owner | Exact accepted model types | Result |
| --- | --- | --- |
| `contracts.identity.definition_ref` | `MeasurementDefinition`, `SourceBindingDefinition` | Build `DefinitionRef` with `definition_id` and `definition_revision` copied unchanged. Set `definition_hash` to the definition's `content_hash`. |
| `contracts.identity.record_ref` | `RawObservation`, `MeasurementSample`, `MeasurementFrame` | Copy `observation_id`, `sample_id` or `frame_id` respectively into `record_id`. Copy `contract_family`, `schema_version` and `content_hash` exactly. |
| `contracts.canonical_json.compute_content_hash` | Both definitions, both catalogs and the three acquisition records | Return the validated model's lowercase `content_hash`. Verify it independently against the prescribed preimage for each of the seven types. |
| `contracts.canonical_json.canonical_bytes` | The 46 public structural models and existing data-only parameter objects | Return the canonical UTF-8 representation with exactly one final LF, as specified below. |

All four functions take one argument named `value`. Retain the parent's
exact parameter names, defaults, keyword rules and return types. Catalogs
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

## 2. Keeping dependencies inward

The shared operations need the exact classes and their wire projections.
The design forbids imports from `contracts` into the three semantic packages,
including imports through private helpers or inside a function. An object
that chooses its own serializer could run caller code. A runtime registry adds mutable state and
requires registration before first use.

**Proposed implementation.** Put the shared model definitions and the
private code they require below the public interfaces in a private part
of `contracts`. Keep a single definition of each class, validator and wire
projection. Keep public loaders, stream operations and cross-document
validation in their semantic packages. The public `models` modules and
package initializers expose the same class objects. Preserve existing
`__module__` assertions, constructor signatures, type hints and imports.
For the moved classes, set the public module name explicitly after class
creation and re-export them from the original module. Keep the public module
globals needed to resolve annotations. Check identity through both imports,
`typing.get_type_hints` on the models and the existing ownership tests. Avoid
mutating the class on each import. Any approach that forces an exception to
the inward rule or breaks a public ownership check requires a new review.

An import scan of the three model modules at C4.2 reaches 18 modules
in those three packages, including the starting modules. Split
mixed reader/writer modules at the projection boundary. Move only the
definitions, construction checks and projections the shared operations
need. A graph test must also check the direction between those private
groups so moving a file cannot hide a forbidden edge.

Two import cycles need explicit treatment. Today `_content_hash` uses
`canonical_json._encode_document`, and `AlgorithmRef` calls `canonical_bytes`
during construction and equality. The models also depend on those helpers.
Extract the document encoder and the parameter-only encoder into a private
module that knows only JSON primitives. Move the internal callers to it,
including the binding parameter checks in `bindings/_source_validation.py`
and `bindings/_definition_io.py`. Preserve the existing parameter encoding
limits and paths. Keep identity types available before factory dispatch.
The factories may use static function-local imports of private model classes.
The public dispatcher imports the projections after the primitive layer
is available. Use explicit exact-class branches with the existing projections.
Exclude plugin discovery, reflection, dynamic imports, registration and
caller hooks. In each cold interpreter, build an algorithm reference with
parameters, a definition, a catalog and an acquisition record.

For example, load a measurement catalog with the existing versioned reader
and select its first definition. Both the public model import and the
private encoder must see the same concrete class. On an exact class match,
encode the existing full definition projection. The factory reads the
three validated fields. An unrelated object with the same property names
fails before any property is read. Test both paths in a cold interpreter.
Verify that every existing family still constructs, validates and emits its
original golden bytes after the internal move. Preserve private-helper
regression tests by targeting the code that actually runs.

Use that example to prove public ownership, signature and type-hint
resolution, exact bytes, cached hash, reference fields, hostile rejection and
cold imports together before moving the other families. Repeat the graph
checks before expanding to bindings and acquisition.

## 3. Dependency evidence

Keep the existing whole-runtime static and dynamic import checks. Extend
`tests/test_runtime_import_boundary.py` to follow direct and transitive
package-local imports from every runtime module in all four packages,
including initializers, private modules and nested imports. Resolve module
paths relative to the importing file's actual package. Include aliases,
absolute imports, relative imports and re-exports. Traverse cycles once per
origin and report a concrete offending path.

| Starting package | Permitted other canonical packages |
| --- | --- |
| contracts | none |
| measurements | contracts |
| bindings | contracts and measurement reference types |
| acquisition | contracts, measurements and bindings |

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
and API reference. Add both pages to navigation. Show the import owner, exact
call and expected output for each shared helper. Link the family-specific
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

## Acceptance evidence for the four backlog gates

1. **Exports.** Exact module and package inventories, identity, signatures,
   byte vectors, hash preimages, reference fields and rejection controls pass
   from source. Exercise the shared surface from the installed wheel.
2. **Documentation.** Run the public examples, check navigation and links,
   build the site strictly and record the six distinctions in review.
3. **Native FDR.** Compare native API and documentation against the baseline
   and run the native regression suite.
4. **Runtime boundaries.** Demonstrate the failing synthetic edges and passing
   owned imports, including cold imports and the four-package dependency graph.

Use focused `unittest` checks during implementation. Changes to the shipped
module inventory require the offline hygiene gate and Python 3.12 installed
proof using its validated wheel. Reconcile the inventoried modules with
`tools/installed_smoke.py`. Record independent review and evidence for each
gate before advancing the backlog.
