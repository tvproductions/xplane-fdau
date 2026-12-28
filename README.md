# xplane-fdau

`xplane-fdau` is the standard-library-only, transport-free flight-data kernel
for X-Plane. It defines the shared Flight Data Acquisition Unit (FDAU) /
Flight Data Interface Unit (FDIU) domain contracts and processing used by
external XPPython3/XPLM and `xplane-webapi` clients, but never connects to
X-Plane itself. It is X-Plane-specific, not simulator-neutral.

The name describes a virtual counterpart to the aircraft equipment that
collects flight data and formats it for recording and other consumers. Here,
external clients collect simulator values; the core defines how that data is
represented and processed.

Version `0.1.0` is unreleased. It has no runtime dependencies and uses only the
Python standard library. For now it supports the Python 3.12 minor line,
matching the interpreter embedded by XPPython3. This does not pin an exact
`3.12.x` patch version.

The core is the home for canonical flight-data acquisition semantics,
recording, recovery, replay, native X-Plane FDR support, edition-pinned ARINC
standards implementations, and X-Plane FDM/FOQA-oriented analysis. Those
capabilities are delivered incrementally; the current native FDR surface is
available from `xplane_fdau.formats.xplane_fdr` and
`xplane_fdau.sinks.xplane_fdr`.

All simulator I/O remains client-owned. This project does not bundle Web API
or XPLM adapters, connections, cadence scheduling, or plugin lifecycle
management. Native X-Plane textual FDR v3/v4 is one deliberately lossy replay
format and recording sink; it is neither the canonical FDAU archive nor an
ARINC recorder format.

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

Read the [contract overview](docs/reference/canonical-contracts.md) and the
[canonical API reference](docs/reference/canonical-api.md) for the model boundaries
and advice on which encoder to import.

## Project roadmap

Development toward the canonical FDAU architecture is tracked in the
[roadmap](ROADMAP.md). The [delivery backlog](BACKLOG.md) records stable slice
IDs, dependencies, specification and plan links, status, and measurable
acceptance gates. The first `0.1.0` release targets the verified canonical
contract kernel through `C4.4`. Acquisition, recording and replay, and the
full native FDR projection follow in successive planned minor releases.
The [backlog method guide](docs/project/backlog-method.md) explains the
designations, evidence rules, and how to adapt the approach elsewhere.

See the [documentation site](https://tvproductions.github.io/xplane-fdau/) for
the [native FDR guide](docs/usage/native-fdr.md) and
[native FDR API reference](docs/reference/native-fdr.md). The
[core-scope amendment](docs/architecture/xplane_fdau_core_scope_amendment.md)
defines the governing ecosystem boundary.
