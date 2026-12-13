"""Resolve and match sample observations to ordered source declarations."""

from __future__ import annotations

from collections.abc import Mapping
from typing import cast

from ..bindings.models import SourceBindingDefinition, SourceSpec
from ..contracts.identity import RecordRef
from ..contracts.values import PayloadReference, PayloadSpec
from ._sample_catalog import _payload_incompatibility, _sample_error
from .models import MeasurementSample, RawObservation


def _observation_path(sample: MeasurementSample, index: int, path: str, suffix: str = "") -> str:
    location = f"{path}/observation_lineage/{index}"
    if sample.observation_lineage[index].kind == "inline":
        return location + "/observation" + suffix
    return location + "/observation_ref"


def _resolve_record[Record: (RawObservation, MeasurementSample)](sample: MeasurementSample, ref: RecordRef, index: Mapping[str, Record], path: str) -> Record:
    record = index.get(ref.record_id)
    if record is None:
        raise _sample_error(sample, path, "record reference must resolve in the supplied closure")
    for field in ("contract_family", "schema_version", "content_hash"):
        if getattr(ref, field) != getattr(record, field):
            raise _sample_error(sample, path + f"/{field}", "record reference pin differs from the supplied record")
    return record


def _source_identity(value: SourceSpec | RawObservation) -> tuple[object, ...]:
    selection = value.resource_selection
    return (
        value.provider.provider_family_id,
        value.adapter.adapter_family_id,
        value.resource_kind,
        value.resource_id,
        tuple(sorted(selection.items())) if isinstance(selection, Mapping) else (),
    )


def _check_source(sample: MeasurementSample, index: int, raw: RawObservation, source: SourceSpec, path: str) -> None:
    for field in ("provider", "adapter", "resource_kind", "resource_id", "resource_selection"):
        if getattr(raw, field) != getattr(source, field):
            raise _sample_error(sample, _observation_path(sample, index, path, f"/{field}"), "observation differs from the bound source")
    payload = raw.value_evidence.payload
    if not isinstance(payload, PayloadReference):
        return
    if not isinstance(source.declared_payload, PayloadSpec):
        location = _observation_path(sample, index, path, "/observed_representation")
        raise _sample_error(sample, location, "source does not declare referenced-byte evidence")
    mismatch = _payload_incompatibility(payload, source.declared_payload)
    if mismatch is not None:
        location = _observation_path(sample, index, path, f"/value_evidence/payload/{mismatch}")
        raise _sample_error(sample, location, "raw payload differs from the source allowance")


def _resolve_observation_lineage(
    sample: MeasurementSample, binding: SourceBindingDefinition, observations: Mapping[str, RawObservation], *, path: str
) -> tuple[tuple[str, RawObservation], ...]:
    required = [("binding.primary", binding.source), *((entry.input_id, entry.source) for entry in binding.dependencies if entry.required)]
    declarations = [
        *required,
        *((entry.input_id, entry.source) for entry in binding.dependencies if not entry.required),
        *((entry.input_id, entry.source) for entry in binding.companions),
    ]
    positions = {_source_identity(source): position for position, (_, source) in enumerate(declarations)}
    resolved: list[tuple[str, RawObservation]] = []
    previous = -1
    for index, lineage in enumerate(sample.observation_lineage):
        raw = cast(RawObservation, lineage.observation)
        if lineage.kind == "reference":
            raw = _resolve_record(sample, cast(RecordRef, lineage.observation_ref), observations, _observation_path(sample, index, path))
        position = positions.get(_source_identity(raw))
        if position is None:
            if previous + 1 < len(declarations):
                _check_source(sample, index, raw, declarations[previous + 1][1], path)
            raise _sample_error(sample, _observation_path(sample, index, path), "observation source is absent from the binding")
        if position <= previous or (previous + 1 < len(required) and position != previous + 1):
            raise _sample_error(sample, f"{path}/observation_lineage/{index}", "lineage must cover required inputs in binding order")
        input_id, source = declarations[position]
        _check_source(sample, index, raw, source, path)
        resolved.append((input_id, raw))
        previous = position
    if previous + 1 < len(required):
        raise _sample_error(sample, path + "/observation_lineage", "lineage is missing a required input")
    return tuple(resolved)
