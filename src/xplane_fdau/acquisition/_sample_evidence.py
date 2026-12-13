"""Validate sample timing, applicability, and ordered binding dispositions."""

from __future__ import annotations

from typing import cast

from ..bindings.models import SourceBindingDefinition, SourceSpec
from ..contracts.errors import ContractValidationError
from ..contracts.timing import difference_clock_readings_ns
from ..contracts.values import _OMITTED
from ..measurements.models import MeasurementDefinition
from ._sample_catalog import _sample_error
from ._sample_lineage import _observation_path
from .models import MeasurementSample, RawObservation

_CONDITION_ORDER = ("unavailable", "orphaned", "read_error", "type_mismatch", "provider_degraded", "stale")


def _age(sample: MeasurementSample, raw: RawObservation, index: int, path: str) -> int | None:
    timing = raw.timing
    if timing.receipt_clock.clock_domain_id != sample.evaluation_clock.clock_domain_id:
        return None
    if timing.receipt_clock != sample.evaluation_clock:
        location = _observation_path(sample, index, path, "/timing/receipt_clock")
        raise _sample_error(sample, location, "receipt and evaluation clock declarations disagree for the same domain")
    location = _observation_path(sample, index, path, "/timing/receipt_reading")
    try:
        age = difference_clock_readings_ns(sample.evaluation_reading, timing.receipt_reading, sample.evaluation_clock)
    except ContractValidationError as error:
        raise _sample_error(sample, location, f"invalid receipt-to-evaluation age: {error}") from error
    if age < 0:
        raise _sample_error(sample, location, "receipt instant is later than evaluation")
    return age


def _check_primary_age(sample: MeasurementSample, measurement: MeasurementDefinition, age: int | None, path: str) -> None:
    claim = _OMITTED if age is None else age
    if sample.freshness_age_ns != claim:
        raise _sample_error(sample, path + "/freshness_age_ns", "primary age must match the exact comparable receipt-to-evaluation difference")
    fresh = measurement.freshness.fresh_for_ns
    if sample.validity == "valid" and fresh is not _OMITTED and (age is None or age > cast(int, fresh)):
        raise _sample_error(sample, path + "/validity", "validity requires a primary age within the fresh interval")


def _representation_mismatch(raw: RawObservation, source: SourceSpec) -> bool:
    if raw.observed_representation != source.declared_representation or raw.observed_element_representation != source.declared_element_representation:
        return True
    shape = source.declared_shape
    if shape.kind == "scalar":
        return bool(raw.observed_shape)
    if shape.kind == "fixed":
        return raw.observed_shape != (shape.length,)
    return len(raw.observed_shape) != 1 or not cast(int, shape.minimum_length) <= raw.observed_shape[0] <= cast(int, shape.maximum_length)


def _conditions(sample: MeasurementSample, raw: RawObservation, source: SourceSpec, *, stale: bool, index: int, path: str) -> tuple[str, ...]:
    conditions: set[str] = set()
    if raw.value_evidence.kind == "absent":
        conditions.add(str(raw.value_evidence.reason))
    if raw.status == "provider_degraded":
        conditions.add("provider_degraded")
    if _representation_mismatch(raw, source):
        conditions.add("type_mismatch")
    elif raw.status == "type_mismatch":
        raise _sample_error(sample, _observation_path(sample, index, path, "/status"), "type mismatch status lacks incompatible observed metadata")
    if stale:
        conditions.add("stale")
    return tuple(condition for condition in _CONDITION_ORDER if condition in conditions)


def _check_applicability(
    sample: MeasurementSample, measurement: MeasurementDefinition, binding: SourceBindingDefinition, lineage: tuple[tuple[str, RawObservation], ...], path: str
) -> None:
    context: dict[str, str] = {}
    for index, (_, raw) in enumerate(lineage):
        for ordinal, selector in enumerate(raw.applicability_context):
            value = context.setdefault(selector.class_id, selector.value)
            if value != selector.value:
                location = _observation_path(sample, index, path, f"/applicability_context/{ordinal}/value")
                raise _sample_error(sample, location, "lineage observations disagree on applicability context")
    primary = {selector.class_id: selector.value for selector in lineage[0][1].applicability_context}
    required = (*measurement.applicability, *binding.applicability)
    excluded = any(selector.class_id in primary and primary[selector.class_id] != selector.value for selector in required)
    missing = any(selector.class_id not in primary for selector in required)
    if excluded != (sample.validity == "not_applicable"):
        raise _sample_error(sample, path + "/validity", "not_applicable requires a confirmed exclusion and is required for that exclusion")
    if missing and not excluded and sample.validity != "unknown":
        raise _sample_error(sample, path + "/validity", "missing primary applicability context requires unknown validity")


def _check_absent_claim(sample: MeasurementSample, input_id: str, condition: str, disposition: str, path: str) -> None:
    reason = "normalization_not_attempted" if disposition == "accept_raw_only" else "input_unusable"
    normalization = sample.normalization
    if normalization.kind != "absent":
        raise _sample_error(sample, path + "/normalization/kind", "first blocking condition requires absent normalization")
    for name, expected in (("reason", reason), ("input_id", input_id), ("condition", condition)):
        if getattr(normalization, name) != expected:
            raise _sample_error(sample, path + f"/normalization/{name}", "absent normalization must identify the first blocking condition")


def _check_disposition(
    sample: MeasurementSample,
    binding: SourceBindingDefinition,
    lineage: tuple[tuple[str, RawObservation], ...],
    conditions: tuple[tuple[str, ...], ...],
    path: str,
) -> None:
    first_blocking = None
    for index, ((input_id, _), flags) in enumerate(zip(lineage, conditions, strict=True)):
        for condition in flags:
            disposition = getattr(binding.failure_policy, condition)
            if disposition == "reject":
                raise _sample_error(sample, _observation_path(sample, index, path), f"binding rejects input {input_id[:160]} for {condition}")
            if first_blocking is None and disposition in ("accept_raw_only", "accept_without_value"):
                first_blocking = (input_id, condition, disposition)
    if first_blocking is not None:
        _check_absent_claim(sample, *first_blocking, path)
        return
    for index, ((_, raw), flags) in enumerate(zip(lineage, conditions, strict=True)):
        if flags and raw.value_evidence.kind == "absent":
            raise _sample_error(sample, _observation_path(sample, index, path), "flagged input requires usable evidence")
    if sample.normalization.reason in ("input_unusable", "normalization_not_attempted"):
        raise _sample_error(sample, path + "/normalization/reason", "no blocking input condition supports this absent normalization")
    if sample.normalization.kind == "succeeded" and not binding.transforms and "type_mismatch" in conditions[0]:
        raise _sample_error(sample, _observation_path(sample, 0, path), "mismatched primary evidence cannot support successful direct normalization")


def _check_condition_quality(sample: MeasurementSample, conditions: tuple[tuple[str, ...], ...], path: str) -> None:
    asserted = set(sample.quality)
    derived = {condition for flags in conditions for condition in flags}
    for flags in conditions:
        for condition in flags:
            if condition not in asserted:
                raise _sample_error(sample, path + "/quality", f"lineage condition {condition} requires its quality flag")
    for index, flag in enumerate(sample.quality):
        if flag in _CONDITION_ORDER and flag not in derived:
            raise _sample_error(sample, f"{path}/quality/{index}", "quality flag lacks corroborating lineage evidence")


def _validate_sample_evidence(
    sample: MeasurementSample,
    measurement: MeasurementDefinition,
    binding: SourceBindingDefinition,
    lineage: tuple[tuple[str, RawObservation], ...],
    *,
    path: str,
) -> None:
    sources = {"binding.primary": binding.source, **{entry.input_id: entry.source for entry in (*binding.dependencies, *binding.companions)}}
    stale_after = measurement.freshness.stale_after_ns
    primary_age = None
    entries: list[tuple[str, ...]] = []
    for index, (input_id, raw) in enumerate(lineage):
        age = _age(sample, raw, index, path)
        if index == 0:
            primary_age = age
        stale = age is not None and stale_after is not _OMITTED and age > cast(int, stale_after)
        entries.append(_conditions(sample, raw, sources[input_id], stale=stale, index=index, path=path))
    conditions = tuple(entries)
    _check_disposition(sample, binding, lineage, conditions, path)
    _check_primary_age(sample, measurement, primary_age, path)
    _check_applicability(sample, measurement, binding, lineage, path)
    _check_condition_quality(sample, conditions, path)
