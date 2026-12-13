"""Synthetic, exactly pinned samples for the cross-contract tests."""

from __future__ import annotations

from dataclasses import replace
from typing import Any

from xplane_fdau.acquisition import (
    AppliedTransform,
    MeasurementSample,
    Normalization,
    ObservationLineage,
    RawObservation,
    RawValueEvidence,
    loads_raw_observation_v1,
)
from xplane_fdau.bindings import SourceBindingDefinition, SourceSpec
from xplane_fdau.contracts import InlineValue, RecordRef
from xplane_fdau.measurements import MeasurementDefinition

from .raw_observation_support import independent_bytes, raw_observation_wire
from .test_binding_catalog_validation import reference
from .test_measurement_sample import sample_args


def observation(source: SourceSpec, **changes: Any) -> RawObservation:
    raw = loads_raw_observation_v1(independent_bytes(raw_observation_wire()))
    fields = dict(
        provider=source.provider,
        adapter=source.adapter,
        resource_kind=source.resource_kind,
        resource_id=source.resource_id,
        resource_selection=source.resource_selection,
        observed_representation="real",
        value_evidence=RawValueEvidence(kind="inline", value=InlineValue(representation="real", value=1.0)),
    )
    return replace(raw, **(fields | changes))


def inline(raw: RawObservation) -> ObservationLineage:
    return ObservationLineage(kind="inline", observation=raw)


def record_pin(record: RawObservation | MeasurementSample) -> RecordRef:
    identity = record.observation_id if isinstance(record, RawObservation) else record.sample_id
    return RecordRef(record_id=identity, contract_family=record.contract_family, schema_version=record.schema_version, content_hash=record.content_hash)


def pinned_sample(measurement: MeasurementDefinition, binding: SourceBindingDefinition, **changes: Any) -> MeasurementSample:
    raw = observation(binding.source)
    fields = sample_args()
    fields.update(
        measurement_ref=reference(measurement),
        binding_ref=reference(binding),
        evaluation_clock=raw.timing.receipt_clock,
        evaluation_reading=raw.timing.receipt_reading,
        freshness_age_ns=0,
        normalization=Normalization(kind="succeeded", value=InlineValue(representation="real", value=1.0), unit=measurement.unit),
        applied_transforms=tuple(AppliedTransform(step_id=step.step_id, algorithm=step.algorithm) for step in binding.transforms),
        observation_lineage=(inline(raw),),
        validity="unknown",
    )
    return MeasurementSample(**(fields | changes))
