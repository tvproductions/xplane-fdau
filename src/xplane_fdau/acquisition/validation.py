"""Cross-contract validation over explicit canonical sample evidence."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import cast

from ..bindings.models import SourceBindingCatalog, SourceBindingDefinition
from ..contracts.errors import ContractShapeError, ContractValidationError
from ..contracts.identity import DefinitionRef
from ..measurements.models import MeasurementCatalog, MeasurementDefinition
from ._frame_closure import _frame_error, _validate_frame_observations, _validate_frame_sample
from ._frame_validation import _FAMILY as _FRAME_FAMILY
from ._sample_catalog import _sample_error, _validate_sample_catalog
from ._sample_evidence import _validate_sample_evidence
from ._sample_lineage import _resolve_observation_lineage, _resolve_record
from ._sample_validation import _FAMILY
from .models import DerivationInput, MeasurementFrame, MeasurementSample, RawObservation

__all__ = ["validate_sample", "validate_sample_closure", "validate_frame"]  # noqa: RUF022 -- canonical specification ownership order

type _DefinitionIndex[Definition] = Mapping[tuple[str, int], Definition]


def _check_argument(value: object, expected: type, path: str, *, identity: str | None = None, family: str = _FAMILY) -> None:
    if type(value) is not expected:
        raise ContractShapeError(f"expected {expected.__name__}", path=path, contract_family=family, identity=identity)


def _record_index[Record: (RawObservation, MeasurementSample)](
    records: tuple[Record, ...], expected: type[Record], path: str, *, sample_id: str | None = None
) -> dict[str, Record]:
    _check_argument(records, tuple, path, identity=sample_id)
    index: dict[str, Record] = {}
    for ordinal, record in enumerate(records):
        location = f"{path}/{ordinal}"
        _check_argument(record, expected, location, identity=sample_id)
        if isinstance(record, RawObservation):
            identity = record.observation_id
            identity_field = "observation_id"
        else:
            identity = record.sample_id
            identity_field = "sample_id"
        if identity in index:
            raise ContractValidationError(
                "duplicate record identity in supplied closure", path=location + f"/{identity_field}", contract_family=record.contract_family, identity=identity
            )
        index[identity] = record
    return index


def _definition_index[Definition: (MeasurementDefinition, SourceBindingDefinition)](definitions: Sequence[Definition]) -> _DefinitionIndex[Definition]:
    return {(item.definition_id, item.definition_revision): item for item in definitions}


def _resolve_definition[Definition: (MeasurementDefinition, SourceBindingDefinition)](
    sample: MeasurementSample, index: _DefinitionIndex[Definition], ref: DefinitionRef, path: str
) -> Definition:
    definition = index.get((ref.definition_id, ref.definition_revision))
    if definition is None:
        raise _sample_error(sample, path, "definition identity and revision must resolve")
    if definition.content_hash != ref.definition_hash:
        raise _sample_error(sample, path + "/definition_hash", "definition reference hash differs from the resolved definition")
    return definition


def _resolve_parents(sample: MeasurementSample, parents: Mapping[str, MeasurementSample], path: str) -> tuple[str, ...]:
    if sample.derivation.kind != "algorithm":
        return ()
    edges: list[str] = []
    for ordinal, item in enumerate(cast(Sequence[DerivationInput], sample.derivation.inputs)):
        location = f"{path}/derivation/inputs/{ordinal}/sample_ref"
        parent = _resolve_record(sample, item.sample_ref, parents, location)
        if parent.normalization.kind != "succeeded":
            raise _sample_error(sample, location, "derivation parent must have succeeded normalization")
        edges.append(parent.sample_id)
    return tuple(edges)


def _validate_one(
    sample: MeasurementSample,
    measurements: _DefinitionIndex[MeasurementDefinition],
    bindings: _DefinitionIndex[SourceBindingDefinition],
    observations: Mapping[str, RawObservation],
    parents: Mapping[str, MeasurementSample],
    *,
    path: str,
) -> tuple[str, ...]:
    measurement = _resolve_definition(sample, measurements, sample.measurement_ref, path + "/measurement_ref")
    binding = _resolve_definition(sample, bindings, sample.binding_ref, path + "/binding_ref")
    _validate_sample_catalog(sample, measurement, binding, path=path)
    lineage = _resolve_observation_lineage(sample, binding, observations, path=path)
    _validate_sample_evidence(sample, measurement, binding, lineage, path=path)
    return _resolve_parents(sample, parents, path)


def _sample_order(entry: tuple[int, MeasurementSample]) -> tuple[str, int, str, int, int, str]:
    _, sample = entry
    measurement = sample.measurement_ref
    binding = sample.binding_ref
    return (measurement.definition_id, measurement.definition_revision, binding.definition_id, binding.definition_revision, sample.sequence, sample.sample_id)


def _check_derivation_cycles(nodes: Mapping[str, tuple[int, MeasurementSample]], edges: Mapping[str, tuple[str, ...]]) -> None:
    complete: set[str] = set()
    for root in nodes:
        if root in complete:
            continue
        active = {root}
        stack = [(root, iter(enumerate(edges[root])))]
        while stack:
            current, inputs = stack[-1]
            edge = next(inputs, None)
            if edge is None:
                stack.pop()
                active.remove(current)
                complete.add(current)
                continue
            index, parent = edge
            if parent in active:
                ordinal, sample = nodes[current]
                path = f"/samples/{ordinal}/derivation/inputs/{index}/sample_ref"
                raise _sample_error(sample, path, "derivation edge creates a cycle")
            if parent not in complete:
                active.add(parent)
                stack.append((parent, iter(enumerate(edges[parent]))))


def validate_sample(
    sample: MeasurementSample,
    measurement_catalog: MeasurementCatalog,
    binding_catalog: SourceBindingCatalog,
    *,
    observations: tuple[RawObservation, ...] = (),
    parent_samples: tuple[MeasurementSample, ...] = (),
) -> None:
    """Validate one sample against its selected definitions and pinned evidence."""
    _check_argument(sample, MeasurementSample, "/sample")
    sample_id = sample.sample_id
    _check_argument(measurement_catalog, MeasurementCatalog, "/measurement_catalog", identity=sample_id)
    _check_argument(binding_catalog, SourceBindingCatalog, "/binding_catalog", identity=sample_id)
    observation_index = _record_index(observations, RawObservation, "/observations", sample_id=sample_id)
    parent_index = _record_index(parent_samples, MeasurementSample, "/parent_samples", sample_id=sample_id)
    measurements = _definition_index(measurement_catalog.definitions)
    bindings = _definition_index(binding_catalog.definitions)
    _validate_one(sample, measurements, bindings, observation_index, parent_index, path="")


def validate_sample_closure(
    samples: tuple[MeasurementSample, ...],
    observations: tuple[RawObservation, ...],
    measurement_catalog: MeasurementCatalog,
    binding_catalog: SourceBindingCatalog,
) -> None:
    """Validate every supplied sample and reject cycles across their parent edges."""
    parent_index = _record_index(samples, MeasurementSample, "/samples")
    observation_index = _record_index(observations, RawObservation, "/observations")
    _check_argument(measurement_catalog, MeasurementCatalog, "/measurement_catalog")
    _check_argument(binding_catalog, SourceBindingCatalog, "/binding_catalog")
    measurements = _definition_index(measurement_catalog.definitions)
    bindings = _definition_index(binding_catalog.definitions)
    nodes = {sample.sample_id: (ordinal, sample) for ordinal, sample in sorted(enumerate(parent_index.values()), key=_sample_order)}
    edges = {
        sample_id: _validate_one(sample, measurements, bindings, observation_index, parent_index, path=f"/samples/{ordinal}")
        for sample_id, (ordinal, sample) in nodes.items()
    }
    _check_derivation_cycles(nodes, edges)


def validate_frame(frame: MeasurementFrame, measurement_catalog: MeasurementCatalog, binding_catalog: SourceBindingCatalog) -> None:
    """Validate a frame's acquisition instant, membership and complete pinned evidence."""
    _check_argument(frame, MeasurementFrame, "/frame", family=_FRAME_FAMILY)
    _check_argument(measurement_catalog, MeasurementCatalog, "/measurement_catalog", identity=frame.frame_id, family=_FRAME_FAMILY)
    _check_argument(binding_catalog, SourceBindingCatalog, "/binding_catalog", identity=frame.frame_id, family=_FRAME_FAMILY)

    # Resolve forward pins without raising a later member's error ahead of an earlier sample.
    parents: dict[str, MeasurementSample] = {}
    observations: dict[str, RawObservation] = {}
    for sample in frame.samples:
        parents.setdefault(sample.sample_id, sample)
    for raw in frame.observations:
        observations.setdefault(raw.observation_id, raw)
    measurements = _definition_index(measurement_catalog.definitions)
    bindings = _definition_index(binding_catalog.definitions)
    seen_ids: set[str] = set()
    seen_keys: set[tuple[DefinitionRef, DefinitionRef, int]] = set()
    nodes: dict[str, tuple[int, MeasurementSample]] = {}
    edges: dict[str, tuple[str, ...]] = {}
    for index, sample in enumerate(frame.samples):
        _validate_frame_sample(frame, sample, index, seen_ids, seen_keys)
        entry = (index, sample)
        if index and _sample_order(entry) < _sample_order((index - 1, frame.samples[index - 1])):
            raise _frame_error(frame, f"/samples/{index}", "frame samples must be in canonical semantic order")
        nodes[sample.sample_id] = entry
        edges[sample.sample_id] = _validate_one(sample, measurements, bindings, observations, parents, path=f"/samples/{index}")
    _check_derivation_cycles(nodes, edges)
    _validate_frame_observations(frame)
