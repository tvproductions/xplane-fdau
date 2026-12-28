# Canonical operations in Python

Use `xplane_fdau.canonical` when a call needs a concrete model from a catalog
or acquisition family. It recognizes the exact owned model classes and calls
the existing family encoders. All operations are local and use only the
Python standard library.

## Pin a definition and a runtime record

A catalog can change between collection and replay. Save its exact definition
revision and digest, along with a reference to the original observation. This
example uses two independent synthetic documents in the installed v1 corpus.
They illustrate the two reference shapes. Each document has its own identity.

```python
from importlib.resources import files

from xplane_fdau import canonical, contracts
from xplane_fdau.measurements import dumps_measurement_catalog_v1, loads_measurement_catalog_v1
from xplane_fdau.acquisition import loads_raw_observation_v1

resources = files("xplane_fdau.conformance").joinpath("v1").joinpath("canonical")
catalog = loads_measurement_catalog_v1(resources.joinpath("measurement_catalog.json").read_bytes())
observation = loads_raw_observation_v1(resources.joinpath("raw_observation.json").read_bytes())
definition = catalog.definitions[0]
pin = canonical.definition_ref(definition)
record = canonical.record_ref(observation)
digest = canonical.compute_content_hash(definition)
encoded = canonical.canonical_bytes(catalog)
assert encoded == dumps_measurement_catalog_v1(catalog)
assert canonical.canonical_bytes({}) == contracts.canonical_bytes({}) == b"{}\n"
assert digest == pin.definition_hash
print(pin.definition_id, pin.definition_revision, digest[:12])
print(record.record_id, record.schema_version)
print(encoded == dumps_measurement_catalog_v1(catalog))
```

Expected output

```text
test.boolean 1 f54509db50da
00000000-0000-4000-8000-000000000001 1
True
```

The first line identifies one catalog entry and shows its digest prefix.
The second gives the raw record's UUID and schema version. The last confirms
byte equality with the versioned serializer. Keep the full digest when
comparing evidence.

## Choose the encoder

`xplane_fdau.contracts.canonical_bytes` is the small encoder for data-only
parameter dictionaries and shared timing and value objects. The same function
is available under `xplane_fdau.contracts.canonical_json`. The empty dictionary
produces the three bytes `{}\n`. Passing the catalog above to this narrower
encoder raises `CanonicalJSONError` at the root.

`canonical.canonical_bytes(value)` accepts those inputs and all 46 owned structural
models. Use it for catalog entries, nested values and records across families.
The example returns the complete catalog including its hashes. The result is
UTF-8 ending with exactly one LF. A nested object keeps its wire form. UTC
instants remain quoted strings with nine fractional digits. A standalone
enum, string or array is outside the accepted root domain. Preserve the field
path on invalid nested parameters and catch `CanonicalJSONError` for
unsupported roots.

## Use the right identity

- `canonical.definition_ref(definition)` accepts a measurement or source-binding
  definition. It returns a `DefinitionRef` carrying its exact ID, revision
  and hash. In the example the pinned ID is `test.boolean`.
- `canonical.record_ref(observation)` returns a `RecordRef` carrying the
  observation UUID, family, schema version and content hash. Samples and
  frames use their own IDs. A catalog has a semantic ID and revision.
  It qualifies for hashing but lacks a runtime UUID.
- `canonical.compute_content_hash(definition)` returns the model's validated
  lowercase content hash. It works for both definitions, both catalogs,
  observations, samples and frames. The example prints the first 12 digits
  of the definition digest.

For a wrong reference or hash input, catch `ContractShapeError` at the root.
Read exceptions from `xplane_fdau.contracts`. A hash pins content. Resolving
the pin and checking the supplied evidence are separate validation steps.

## Why hashing the dump gives a different answer

A full record contains its own hash. Its hash input omits just that root
property and retains the nested hashes. A definition's hash input includes
the catalog's family and version and its entry with the entry hash omitted.
Serializing the definition alone produces the full entry with that hash.
Use the hash helper when checking a stored reference.

## Read and validate v1 data

The [measurement catalog](measurement-catalogs.md) and
[source binding catalog](source-binding-catalogs.md) guides cover versioned
loaders, validation, exceptions and schema links. Use the binding validator
to check both catalogs together. The [raw observation](raw-observations.md)
and [measurement sample](measurement-samples.md) guides explain evidence
and lineage. Follow their validation rules when resolving references.

The frame family provides `loads_measurement_frame_v1` and
`dumps_measurement_frame_v1` in `xplane_fdau.acquisition`. Use
`validate_frame` with the supplied catalogs to check its closure. The
[frame schema](../schemas/measurement-frame-v1.schema.json)
describes wire shape. Use public loaders for canonical-domain, hash and
semantic errors. See the [evidence overview](canonical-contracts.md).
