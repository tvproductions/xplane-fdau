"""Canonical operations on validated family models."""

from xplane_fdau.acquisition import MeasurementFrame, MeasurementSample, RawObservation
from xplane_fdau.bindings import SourceBindingCatalog, SourceBindingDefinition
from xplane_fdau.contracts import ContractShapeError, DefinitionRef, RecordRef
from xplane_fdau.measurements import MeasurementCatalog, MeasurementDefinition

__all__ = ["compute_content_hash", "definition_ref", "record_ref"]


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
