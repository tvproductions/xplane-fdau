"""Explicit wire projection for a measurement frame."""

from __future__ import annotations

from collections.abc import Callable

from ..contracts.provenance import ProducerIdentity, _producer_wire
from ..contracts.timing import (
    ClockAnchor,
    ClockDomain,
    ClockReading,
    UtcInstant,
    _clock_anchor_wire,
    _clock_domain_wire,
    _clock_reading_wire,
    _utc_instant_wire,
)
from ..contracts.values import _OMITTED
from ._raw_wire import _NOT_OWNED, _owned, _raw_observation_wire
from ._sample_wire import _measurement_sample_wire, _owned_items
from .models import MeasurementFrame, MeasurementSample, RawObservation


def _frame_members[T](value: object, expected: type[T], project: Callable[[T], dict[str, object]]) -> object:
    # Keep oversize inputs intact for the shape check without projecting their entries.
    if isinstance(value, (list, tuple)) and len(value) > 65535:
        return value
    return _owned_items(value, expected, project)


def _measurement_frame_wire(value: MeasurementFrame, *, include_hash: bool = True) -> dict[str, object]:
    fields: dict[str, object] = {
        "contract_family": value.contract_family,
        "schema_version": value.schema_version,
        "frame_id": value.frame_id,
        "producer": _owned(value.producer, ProducerIdentity, _producer_wire),
        "session_id": value.session_id,
        "stream_id": value.stream_id,
        "epoch_id": value.epoch_id,
        "sequence": value.sequence,
        "acquisition_clock": _owned(value.acquisition_clock, ClockDomain, _clock_domain_wire),
        "acquisition_reading": _owned(value.acquisition_reading, ClockReading, _clock_reading_wire),
    }
    if value.acquisition_utc is not _OMITTED:
        fields["acquisition_utc"] = _utc_instant_wire(value.acquisition_utc) if type(value.acquisition_utc) is UtcInstant else _NOT_OWNED
    if value.acquisition_anchor is not _OMITTED:
        fields["acquisition_anchor"] = _owned(value.acquisition_anchor, ClockAnchor, _clock_anchor_wire)
    fields["samples"] = _frame_members(value.samples, MeasurementSample, _measurement_sample_wire)
    fields["observations"] = _frame_members(value.observations, RawObservation, _raw_observation_wire)
    if value.limitations is not _OMITTED:
        fields["limitations"] = value.limitations
    if include_hash:
        fields["content_hash"] = value.content_hash
    return fields
