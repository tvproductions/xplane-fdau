# Measurement samples

A version-1 `MeasurementSample` records a producer's normalized value or an
explicit reason it is absent. It pins the measurement and binding definitions
by ID, revision, and hash. Ordered lineage carries each consumed raw observation
inline or pins it by record ID, family, schema version, and hash.

The following example represents evaluation 12 ms after receipt in the same
host-monotonic clock domain. That clock declares a resolution of 1,000 ns.
The reading stays in its declared clock unit, while the optional
`freshness_age_ns` always stores integer nanoseconds. An age of zero is an
explicit value. Leave the field omitted when an exact age is unavailable.

```python
from dataclasses import replace
from io import BytesIO

from xplane_fdau.acquisition import (
    Derivation,
    MeasurementSample,
    Normalization,
    ObservationLineage,
    RawObservation,
    RawValueEvidence,
    dump_measurement_sample_v1,
    dumps_measurement_sample_v1,
    load_measurement_sample_v1,
)
from xplane_fdau.contracts import (
    AdapterIdentity,
    ClockDomain,
    ClockReading,
    DefinitionRef,
    InlineValue,
    ObservationTiming,
    ProducerIdentity,
    ProviderIdentity,
    RecordRef,
    UnitSpec,
    UtcInstant,
)


def uid(number):
    return f"00000000-0000-4000-8000-{number:012d}"


family_prefix = "https://tvproductions.github.io/xplane-fdau/contracts/"
producer = ProducerIdentity(
    implementation_id="example.capture",
    implementation_version="1",
    producer_instance_id=uid(1),
)
clock = ClockDomain(
    clock_domain_id=uid(2),
    kind="host_monotonic",
    unit="nanosecond",
    resolution=1_000,
    origin="capture process",
    scope="example session",
    producer_instance_id=producer.producer_instance_id,
)
observation = RawObservation(
    contract_family=family_prefix + "raw-observation",
    schema_version=1,
    observation_id=uid(3),
    producer=producer,
    provider=ProviderIdentity(provider_family_id="example.provider", provider_version="1"),
    adapter=AdapterIdentity(adapter_family_id="example.adapter", adapter_version="1"),
    session_id=uid(4),
    stream_id=uid(5),
    epoch_id=uid(6),
    sequence=0,
    connection_generation=0,
    source_generation=0,
    resource_kind="example.dataref",
    resource_id="example/altitude_metres",
    observed_shape=(),
    observed_representation="real",
    value_evidence=RawValueEvidence(kind="inline", value=InlineValue(representation="real", value=123.0)),
    timing=ObservationTiming(
        receipt_clock=clock,
        receipt_reading=ClockReading(clock_domain_id=clock.clock_domain_id, value=20_000_000),
        receipt_utc=UtcInstant(value="2026-11-22T00:00:00.000000000Z"),
    ),
    applicability_context=(),
    status="ok",
    limitations=(),
)


def lineage(raw):
    return ObservationLineage(
        kind="reference",
        observation_ref=RecordRef(
            record_id=raw.observation_id,
            contract_family=raw.contract_family,
            schema_version=raw.schema_version,
            content_hash=raw.content_hash,
        ),
    )


sample = MeasurementSample(
    contract_family=family_prefix + "measurement-sample",
    schema_version=1,
    sample_id=uid(7),
    producer=producer,
    session_id=observation.session_id,
    stream_id=observation.stream_id,
    epoch_id=observation.epoch_id,
    sequence=0,
    measurement_ref=DefinitionRef(definition_id="example.altitude", definition_revision=1, definition_hash="a" * 64),
    binding_ref=DefinitionRef(definition_id="example.altitude_binding", definition_revision=1, definition_hash="b" * 64),
    evaluation_clock=clock,
    evaluation_reading=ClockReading(clock_domain_id=clock.clock_domain_id, value=32_000_000),
    normalization=Normalization(
        kind="succeeded",
        value=InlineValue(representation="real", value=123.0),
        unit=UnitSpec(kind="unit", quantity_id="example.length", unit_id="example.metre"),
    ),
    applied_transforms=(),
    validity="valid",
    quality=(),
    observation_lineage=(lineage(observation),),
    derivation=Derivation(kind="direct"),
    freshness_age_ns=12_000_000,
)
with BytesIO() as stream:
    dump_measurement_sample_v1(sample, stream)
    wire = stream.getvalue()
    stream.seek(0)
    restored = load_measurement_sample_v1(stream, source="example sample")

missing = replace(
    observation,
    observation_id=uid(8),
    sequence=1,
    status="unavailable",
    value_evidence=RawValueEvidence(kind="absent", reason="unavailable"),
)
unavailable = replace(
    sample,
    sample_id=uid(9),
    sequence=1,
    normalization=Normalization(
        kind="absent",
        reason="normalization_not_attempted",
        input_id="example.primary",
        condition="unavailable",
    ),
    validity="unknown",
    quality=("unavailable",),
    observation_lineage=(lineage(missing),),
)
assert dumps_measurement_sample_v1(restored) == wire
```

Keep the referenced raw records with the sample so their pins can be resolved
later. C3.3 defines validation against the supplied catalogs and lineage,
including exact receipt-to-evaluation age and freshness classification.
For interchange shape, see the
[version-1 measurement-sample schema](../schemas/measurement-sample-v1.schema.json).
