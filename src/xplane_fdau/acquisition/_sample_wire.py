"""Explicit wire projections for owned measurement samples."""

from __future__ import annotations

from collections.abc import Callable
from typing import TYPE_CHECKING

from ..bindings.models import FailureCondition
from ..contracts.identity import AlgorithmRef, DefinitionRef, RecordRef, _algorithm_ref_wire, _definition_ref_wire, _record_ref_wire
from ..contracts.provenance import ProducerIdentity, _producer_wire
from ..contracts.timing import ClockDomain, ClockReading, _clock_domain_wire, _clock_reading_wire
from ..contracts.values import _OMITTED, InlineValue, PayloadReference, UnitSpec, _inline_value_wire, _payload_reference_wire, _unit_spec_wire
from ..measurements.models import QualityFlag, ValidityState
from ._raw_wire import _owned, _raw_observation_wire
from .models import AppliedTransform, Derivation, DerivationInput, Normalization, NormalizedAbsentReason, ObservationLineage, RawObservation

if TYPE_CHECKING:
    from .models import MeasurementSample


def _owned_items[T](value: object, expected: type[T], serialize: Callable[[T], dict[str, object]]) -> object:
    if isinstance(value, (tuple, list)):
        return tuple(_owned(item, expected, serialize) for item in value)
    return value


def _applied_transform_wire(value: AppliedTransform) -> dict[str, object]:
    return {"step_id": value.step_id, "algorithm": _owned(value.algorithm, AlgorithmRef, _algorithm_ref_wire)}


def _lineage_wire(value: ObservationLineage) -> dict[str, object]:
    fields: dict[str, object] = {"kind": value.kind}
    if value.observation is not _OMITTED:
        fields["observation"] = _owned(value.observation, RawObservation, _raw_observation_wire)
    if value.observation_ref is not _OMITTED:
        fields["observation_ref"] = _owned(value.observation_ref, RecordRef, _record_ref_wire)
    return fields


def _normalization_wire(value: Normalization) -> dict[str, object]:
    fields: dict[str, object] = {"kind": value.kind}
    if value.value is not _OMITTED:
        fields["value"] = _owned(value.value, InlineValue, _inline_value_wire)
    if value.payload is not _OMITTED:
        fields["payload"] = _owned(value.payload, PayloadReference, _payload_reference_wire)
    if value.unit is not _OMITTED:
        fields["unit"] = _owned(value.unit, UnitSpec, _unit_spec_wire)
    if value.reason is not _OMITTED:
        fields["reason"] = str(value.reason) if type(value.reason) is NormalizedAbsentReason else value.reason
    if value.input_id is not _OMITTED:
        fields["input_id"] = value.input_id
    if value.condition is not _OMITTED:
        fields["condition"] = str(value.condition) if type(value.condition) is FailureCondition else value.condition
    if value.failed_step_id is not _OMITTED:
        fields["failed_step_id"] = value.failed_step_id
    return fields


def _derivation_input_wire(value: DerivationInput) -> dict[str, object]:
    return {"input_id": value.input_id, "sample_ref": _owned(value.sample_ref, RecordRef, _record_ref_wire)}


def _derivation_wire(value: Derivation) -> dict[str, object]:
    fields: dict[str, object] = {"kind": value.kind}
    if value.algorithm is not _OMITTED:
        fields["algorithm"] = _owned(value.algorithm, AlgorithmRef, _algorithm_ref_wire)
    if value.inputs is not _OMITTED:
        fields["inputs"] = _owned_items(value.inputs, DerivationInput, _derivation_input_wire)
    return fields


def _measurement_sample_wire(value: MeasurementSample, *, include_hash: bool = True) -> dict[str, object]:
    """Project declared evidence while preserving ordered arrays and omissions."""
    quality: object = value.quality
    if isinstance(quality, (tuple, list)):
        quality = tuple(str(item) if type(item) is QualityFlag else item for item in quality)
    fields: dict[str, object] = {
        "contract_family": value.contract_family,
        "schema_version": value.schema_version,
        "sample_id": value.sample_id,
        "producer": _owned(value.producer, ProducerIdentity, _producer_wire),
        "session_id": value.session_id,
        "stream_id": value.stream_id,
        "epoch_id": value.epoch_id,
        "sequence": value.sequence,
        "measurement_ref": _owned(value.measurement_ref, DefinitionRef, _definition_ref_wire),
        "binding_ref": _owned(value.binding_ref, DefinitionRef, _definition_ref_wire),
        "evaluation_clock": _owned(value.evaluation_clock, ClockDomain, _clock_domain_wire),
        "evaluation_reading": _owned(value.evaluation_reading, ClockReading, _clock_reading_wire),
        "normalization": _owned(value.normalization, Normalization, _normalization_wire),
        "applied_transforms": _owned_items(value.applied_transforms, AppliedTransform, _applied_transform_wire),
        "validity": str(value.validity) if type(value.validity) is ValidityState else value.validity,
        "quality": quality,
        "observation_lineage": _owned_items(value.observation_lineage, ObservationLineage, _lineage_wire),
        "derivation": _owned(value.derivation, Derivation, _derivation_wire),
    }
    if value.freshness_age_ns is not _OMITTED:
        fields["freshness_age_ns"] = value.freshness_age_ns
    if include_hash:
        fields["content_hash"] = value.content_hash
    return fields
