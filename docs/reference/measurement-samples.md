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

from xplane_fdau import bindings, measurements
from xplane_fdau.acquisition import (
    Derivation,
    DerivationInput,
    MeasurementSample,
    Normalization,
    ObservationLineage,
    RawObservation,
    RawValueEvidence,
    dump_measurement_sample_v1,
    dumps_measurement_sample_v1,
    load_measurement_sample_v1,
    validate_sample,
    validate_sample_closure,
)
from xplane_fdau.contracts import (
    AdapterIdentity,
    AlgorithmRef,
    Authority,
    ClockDomain,
    ClockReading,
    ContractValidationError,
    DefinitionRef,
    InlineValue,
    ObservationTiming,
    ProducerIdentity,
    ProvenanceSource,
    ProviderIdentity,
    RecordRef,
    RepresentationSpec,
    ShapeSpec,
    UnitSpec,
    UtcInstant,
    ValueRepresentation,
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


authority = Authority(authority_id="example.authority", authority_revision=1)
provenance = [ProvenanceSource(source_id="example.source", source_revision=1, scope="Synthetic example")]
unit = UnitSpec(kind="unit", quantity_id="example.length", unit_id="example.metre")
measurement = measurements.MeasurementDefinition(
    definition_id="example.altitude", definition_revision=1,
    authority=authority, provenance=provenance, title="Altitude",
    description="Synthetic altitude in metres", limitations=[], quantity_id="example.length",
    representation=RepresentationSpec(kind="real"), unit=unit,
    numeric=measurements.NumericSpec(storage_precision_bits=64, resolution=1.0),
    coordinates=measurements.CoordinateSpec(kind="not_applicable"),
    freshness=measurements.FreshnessSpec(fresh_for_ns=15_000_000, stale_after_ns=30_000_000),
    interpolation_policy="prohibited", discontinuity_policy="preserve",
    allowed_validity=["unknown", "valid"], allowed_quality=["unavailable"],
    sensitivity="unknown", applicability=[],
)
measurement_catalog = measurements.MeasurementCatalog(
    contract_family=family_prefix + "measurement-catalog", schema_version=1,
    catalog_id="example.measurements", catalog_revision=1,
    authority=authority, provenance=provenance, definitions=[measurement],
)
measurement_ref = DefinitionRef(
    definition_id=measurement.definition_id, definition_revision=measurement.definition_revision,
    definition_hash=measurement.content_hash,
)
reject = bindings.FailureDisposition.REJECT
binding = bindings.SourceBindingDefinition(
    definition_id="example.altitude_binding", definition_revision=1,
    authority=authority, provenance=provenance, measurement_ref=measurement_ref,
    source=bindings.SourceSpec(
        provider=observation.provider, adapter=observation.adapter,
        resource_kind=observation.resource_kind, resource_id=observation.resource_id,
        declared_representation=ValueRepresentation.REAL, declared_shape=ShapeSpec(kind="scalar"),
        native_unit=unit,
    ),
    applicability=[], dependencies=[], companions=[], transforms=[],
    failure_policy=bindings.FailurePolicy(
        unavailable=bindings.FailureDisposition.ACCEPT_RAW_ONLY,
        orphaned=reject, stale=reject, read_error=reject, type_mismatch=reject, provider_degraded=reject,
    ),
    acquisition_phase=bindings.AcquisitionPhase.UNKNOWN,
    replay_policy=bindings.BindingReplayPolicy.PRESERVE, limitations=[],
)
binding_catalog = bindings.SourceBindingCatalog(
    contract_family=family_prefix + "source-binding-catalog", schema_version=1,
    catalog_id="example.bindings", catalog_revision=1,
    authority=authority, provenance=provenance, definitions=[binding],
)
binding_ref = DefinitionRef(
    definition_id=binding.definition_id, definition_revision=binding.definition_revision,
    definition_hash=binding.content_hash,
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
    measurement_ref=measurement_ref,
    binding_ref=binding_ref,
    evaluation_clock=clock,
    evaluation_reading=ClockReading(clock_domain_id=clock.clock_domain_id, value=32_000_000),
    normalization=Normalization(
        kind="succeeded",
        value=InlineValue(representation="real", value=123.0),
        unit=unit,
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
        input_id="binding.primary",
        condition="unavailable",
    ),
    validity="unknown",
    quality=("unavailable",),
    observation_lineage=(lineage(missing),),
)
assert dumps_measurement_sample_v1(restored) == wire
```

## Validate against supplied evidence

Keep the referenced raw records and the exact catalog revisions with the
sample. Loading verifies the version-1 record, including its hash. Call
`validate_sample` to check the loaded record against its catalogs and
observations. Supply any referenced parent samples through `parent_samples`.
Call `validate_sample_closure` to check every supplied sample and verify that
the parent graph is complete and acyclic. Both calls check recorded evidence
without fetching data or running transforms.

```python
validate_sample(restored, measurement_catalog, binding_catalog, observations=(observation,))
validate_sample(unavailable, measurement_catalog, binding_catalog, observations=(missing,))

parent_ref = RecordRef(
    record_id=restored.sample_id, contract_family=restored.contract_family,
    schema_version=restored.schema_version, content_hash=restored.content_hash,
)
derived = replace(
    restored, sample_id=uid(10), sequence=2,
    derivation=Derivation(
        kind="algorithm",
        algorithm=AlgorithmRef(
            definition_id="example.derive", definition_revision=1, definition_hash="a" * 64, parameters={},
        ),
        inputs=(DerivationInput(input_id="example.previous", sample_ref=parent_ref),),
    ),
)
validate_sample_closure((derived, restored), (observation,), measurement_catalog, binding_catalog)

wrong_age = replace(restored, freshness_age_ns=1)
with BytesIO(dumps_measurement_sample_v1(wrong_age)) as stream:
    loaded = load_measurement_sample_v1(stream)
try:
    validate_sample(loaded, measurement_catalog, binding_catalog, observations=(observation,))
except ContractValidationError as error:
    validation_identity, validation_path = error.identity, error.path
else:
    raise AssertionError("validation accepted a mismatched age")
```

Exact age requires matching clock declarations and a non-negative elapsed
time representable in integer nanoseconds. Across distinct clock domains,
omit `freshness_age_ns`. The field describes only the primary observation.
Any consumed observation with an exact age greater than `stale_after_ns`
establishes staleness. The binding's stale disposition governs whether the
sample can be accepted. When `fresh_for_ns` is declared, valid samples need
a known primary age at or below that threshold.

For interchange shape, see the
[version-1 measurement-sample schema](../schemas/measurement-sample-v1.schema.json).
