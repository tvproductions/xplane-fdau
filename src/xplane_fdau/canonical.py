"""Canonical operations on validated family models."""

from xplane_fdau import acquisition, bindings, contracts, measurements
from xplane_fdau.acquisition import (
    MeasurementFrame,
    MeasurementSample,
    RawObservation,
    dumps_measurement_frame_v1,
    dumps_measurement_sample_v1,
    dumps_raw_observation_v1,
)
from xplane_fdau.acquisition._raw_wire import _raw_evidence_wire
from xplane_fdau.acquisition._sample_wire import _applied_transform_wire, _derivation_input_wire, _derivation_wire, _lineage_wire, _normalization_wire
from xplane_fdau.bindings import SourceBindingCatalog, SourceBindingDefinition, dumps_source_binding_catalog_v1
from xplane_fdau.bindings._model_io import (
    _binding_input_ref_wire,
    _companion_source_wire,
    _failure_policy_wire,
    _source_binding_definition_wire,
    _source_spec_wire,
    _transform_input_wire,
    _transform_step_wire,
)
from xplane_fdau.contracts import ContractShapeError, DefinitionRef, RecordRef
from xplane_fdau.contracts.canonical_json import _encode_document
from xplane_fdau.contracts.identity import _algorithm_ref_wire, _definition_ref_wire, _record_ref_wire
from xplane_fdau.contracts.provenance import _adapter_wire, _authority_wire, _producer_wire, _provenance_source_wire, _provider_wire
from xplane_fdau.measurements import MeasurementCatalog, MeasurementDefinition, dumps_measurement_catalog_v1
from xplane_fdau.measurements._definition_io import (
    _applicability_selector_wire,
    _axis_spec_wire,
    _coordinate_spec_wire,
    _enumeration_member_wire,
    _enumeration_spec_wire,
    _freshness_spec_wire,
    _measurement_definition_wire,
    _numeric_spec_wire,
)

__all__ = ["canonical_bytes", "compute_content_hash", "definition_ref", "record_ref"]


def definition_ref(value: MeasurementDefinition | SourceBindingDefinition) -> DefinitionRef:
    """Pin a measurement or binding definition to its exact revision and digest."""
    if type(value) is MeasurementDefinition or type(value) is SourceBindingDefinition:
        return DefinitionRef(
            definition_id=value.definition_id,
            definition_revision=value.definition_revision,
            definition_hash=value.content_hash,
        )
    raise ContractShapeError("expected a measurement or binding definition", path="")


def record_ref(value: RawObservation | MeasurementSample | MeasurementFrame) -> RecordRef:
    """Pin a validated runtime record, retaining its own family and version."""
    if type(value) is RawObservation:
        record_id = value.observation_id
    elif type(value) is MeasurementSample:
        record_id = value.sample_id
    elif type(value) is MeasurementFrame:
        record_id = value.frame_id
    else:
        raise ContractShapeError("expected an observation, sample or frame", path="")
    return RecordRef(
        record_id=record_id,
        contract_family=value.contract_family,
        schema_version=value.schema_version,
        content_hash=value.content_hash,
    )


def compute_content_hash(
    value: MeasurementCatalog | SourceBindingCatalog | MeasurementDefinition | SourceBindingDefinition | RawObservation | MeasurementSample | MeasurementFrame,
) -> str:
    """Return the model's validated self-hash, including family context for definitions."""
    kind = type(value)
    if (
        kind is MeasurementCatalog
        or kind is SourceBindingCatalog
        or kind is MeasurementDefinition
        or kind is SourceBindingDefinition
        or kind is RawObservation
        or kind is MeasurementSample
        or kind is MeasurementFrame
    ):
        return value.content_hash
    raise ContractShapeError("expected a self-hashed canonical model", path="")


def canonical_bytes(value: object) -> bytes:
    """Return a complete v1 document, nested wire value, or parameter object with one LF."""
    if type(value) is MeasurementCatalog:
        return dumps_measurement_catalog_v1(value)
    if type(value) is SourceBindingCatalog:
        return dumps_source_binding_catalog_v1(value)
    if type(value) is RawObservation:
        return dumps_raw_observation_v1(value)
    if type(value) is MeasurementSample:
        return dumps_measurement_sample_v1(value)
    if type(value) is MeasurementFrame:
        return dumps_measurement_frame_v1(value)
    return _contracts_bytes(value)


def _contracts_bytes(value: object) -> bytes:
    if type(value) is contracts.DefinitionRef:
        return _encode_document(_definition_ref_wire(value))
    if type(value) is contracts.RecordRef:
        return _encode_document(_record_ref_wire(value))
    if type(value) is contracts.AlgorithmRef:
        return _encode_document(_algorithm_ref_wire(value))
    if type(value) is contracts.Authority:
        return _encode_document(_authority_wire(value))
    if type(value) is contracts.ProvenanceSource:
        return _encode_document(_provenance_source_wire(value))
    if type(value) is contracts.ProducerIdentity:
        return _encode_document(_producer_wire(value))
    if type(value) is contracts.ProviderIdentity:
        return _encode_document(_provider_wire(value))
    if type(value) is contracts.AdapterIdentity:
        return _encode_document(_adapter_wire(value))
    return _measurements_bytes(value)


def _measurements_bytes(value: object) -> bytes:
    if type(value) is measurements.AxisSpec:
        return _encode_document(_axis_spec_wire(value))
    if type(value) is measurements.CoordinateSpec:
        return _encode_document(_coordinate_spec_wire(value))
    if type(value) is measurements.NumericSpec:
        return _encode_document(_numeric_spec_wire(value))
    if type(value) is measurements.EnumerationMember:
        return _encode_document(_enumeration_member_wire(value))
    if type(value) is measurements.EnumerationSpec:
        return _encode_document(_enumeration_spec_wire(value))
    if type(value) is measurements.FreshnessSpec:
        return _encode_document(_freshness_spec_wire(value))
    if type(value) is measurements.ApplicabilitySelector:
        return _encode_document(_applicability_selector_wire(value))
    if type(value) is measurements.MeasurementDefinition:
        return _encode_document(_measurement_definition_wire(value))
    return _bindings_bytes(value)


def _bindings_bytes(value: object) -> bytes:
    if type(value) is bindings.BindingInputRef:
        return _encode_document(_binding_input_ref_wire(value))
    if type(value) is bindings.CompanionSource:
        return _encode_document(_companion_source_wire(value))
    if type(value) is bindings.TransformInput:
        return _encode_document(_transform_input_wire(value))
    if type(value) is bindings.TransformStep:
        return _encode_document(_transform_step_wire(value))
    if type(value) is bindings.FailurePolicy:
        return _encode_document(_failure_policy_wire(value))
    if type(value) is bindings.SourceSpec:
        return _encode_document(_source_spec_wire(value))
    if type(value) is bindings.SourceBindingDefinition:
        return _encode_document(_source_binding_definition_wire(value))
    return _acquisition_bytes(value)


def _acquisition_bytes(value: object) -> bytes:
    if type(value) is acquisition.RawValueEvidence:
        return _encode_document(_raw_evidence_wire(value))
    if type(value) is acquisition.AppliedTransform:
        return _encode_document(_applied_transform_wire(value))
    if type(value) is acquisition.ObservationLineage:
        return _encode_document(_lineage_wire(value))
    if type(value) is acquisition.Normalization:
        return _encode_document(_normalization_wire(value))
    if type(value) is acquisition.DerivationInput:
        return _encode_document(_derivation_input_wire(value))
    if type(value) is acquisition.Derivation:
        return _encode_document(_derivation_wire(value))
    return contracts.canonical_bytes(value)
