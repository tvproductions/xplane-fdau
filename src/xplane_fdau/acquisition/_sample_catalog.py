"""Catalog-dependent checks for canonical measurement samples."""

from __future__ import annotations

from collections.abc import Sequence
from typing import cast

from ..bindings.models import SourceBindingDefinition, TransformStep
from ..bindings.validation import _validate_binding_compatibility
from ..contracts.errors import ContractValidationError
from ..contracts.values import _OMITTED, InlineValue, PayloadReference, PayloadSpec, RepresentationSpec
from ..measurements.models import EnumerationMember, EnumerationSpec, MeasurementDefinition, NumericSpec
from .models import MeasurementSample


def _sample_error(sample: MeasurementSample, path: str, message: str) -> ContractValidationError:
    return ContractValidationError(message, path=path, contract_family=sample.contract_family, identity=sample.sample_id)


def _payload_incompatibility(payload: PayloadReference, declaration: PayloadSpec) -> str | None:
    if payload.media_type not in cast(Sequence[str], declaration.allowed_media_types):
        return "media_type"
    if payload.storage_role not in cast(Sequence[str], declaration.allowed_storage_roles):
        return "storage_role"
    return None


def _normalized_elements(sample: MeasurementSample, value: InlineValue, representation: RepresentationSpec, path: str) -> tuple[object, ...]:
    if value.representation != representation.kind:
        raise _sample_error(sample, path + "/representation", "normalized representation differs from the measurement")
    if value.element_representation != representation.element_representation:
        raise _sample_error(sample, path + "/element_representation", "normalized element representation differs from the measurement")
    if not isinstance(value.value, tuple):
        return (value.value,)
    elements = cast(tuple[object, ...], value.value)
    if representation.kind in ("vector", "fixed_array") and len(elements) != representation.length:
        raise _sample_error(sample, path + "/value", "normalized length differs from the measurement")
    if representation.kind == "variable_array" and not cast(int, representation.minimum_length) <= len(elements) <= cast(int, representation.maximum_length):
        raise _sample_error(sample, path + "/value", "normalized length outside the measurement bounds")
    return elements


def _check_enumeration(sample: MeasurementSample, enumeration: EnumerationSpec, elements: tuple[object, ...], path: str, *, array: bool) -> None:
    codes = {member.code for member in cast(tuple[EnumerationMember, ...], enumeration.members) if member.kind != "reserved"}
    for index, element in enumerate(elements):
        if element not in codes:
            location = f"{path}/{index}" if array else path
            raise _sample_error(sample, location, "normalized enumeration code is undeclared or reserved")


def _range_evidence(sample: MeasurementSample, numeric: NumericSpec, elements: tuple[object, ...], path: str, *, array: bool) -> tuple[bool, bool]:
    minimum = cast(int | float, numeric.minimum) if numeric.minimum is not _OMITTED else None
    maximum = cast(int | float, numeric.maximum) if numeric.maximum is not _OMITTED else None
    outside = False
    at_boundary = False
    for index, element in enumerate(cast(tuple[int | float, ...], elements)):
        if (minimum is not None and element < minimum) or (maximum is not None and element > maximum):
            if "out_of_declared_range" not in sample.quality:
                location = f"{path}/normalization/value/value/{index}" if array else path + "/normalization/value/value"
                raise _sample_error(sample, location, "out-of-range value requires its quality flag")
            outside = True
        at_boundary = at_boundary or element in (minimum, maximum)
    return outside, at_boundary


def _check_normalization(sample: MeasurementSample, measurement: MeasurementDefinition, path: str) -> tuple[bool, bool]:
    range_evidence = (False, False)
    normalization = sample.normalization
    if normalization.kind != "succeeded":
        return range_evidence
    if isinstance(normalization.payload, PayloadReference):
        declaration = measurement.representation.payload
        if not isinstance(declaration, PayloadSpec):
            raise _sample_error(sample, path + "/normalization/payload", "measurement requires an inline value")
        mismatch = _payload_incompatibility(normalization.payload, declaration)
        if mismatch is not None:
            raise _sample_error(sample, path + f"/normalization/payload/{mismatch}", "normalized payload differs from the measurement allowance")
    else:
        value = cast(InlineValue, normalization.value)
        elements = _normalized_elements(sample, value, measurement.representation, path + "/normalization/value")
        is_array = isinstance(value.value, tuple)
        if isinstance(measurement.enumeration, EnumerationSpec):
            _check_enumeration(sample, measurement.enumeration, elements, path + "/normalization/value/value", array=is_array)
        if isinstance(measurement.numeric, NumericSpec):
            range_evidence = _range_evidence(sample, measurement.numeric, elements, path, array=is_array)
    if normalization.unit != measurement.unit:
        raise _sample_error(sample, path + "/normalization/unit", "normalized unit differs from the measurement")
    return range_evidence


def _expected_prefix(sample: MeasurementSample, transforms: Sequence[TransformStep], path: str) -> Sequence[TransformStep]:
    normalization = sample.normalization
    if normalization.kind == "succeeded":
        return transforms
    if normalization.reason == "normalization_failed":
        for index, step in enumerate(transforms):
            if step.step_id == normalization.failed_step_id:
                return transforms[:index]
        raise _sample_error(sample, path + "/normalization/failed_step_id", "failed step must name a declared transform")
    return ()


def _check_transform_prefix(sample: MeasurementSample, expected: Sequence[TransformStep], path: str) -> None:
    if len(sample.applied_transforms) != len(expected):
        raise _sample_error(sample, path, "applied transforms must contain the exact completed prefix")
    for index, (actual, declared) in enumerate(zip(sample.applied_transforms, expected, strict=True)):
        location = f"{path}/{index}"
        if actual.step_id != declared.step_id:
            raise _sample_error(sample, location + "/step_id", "applied step differs from the binding prefix")
        if actual.algorithm != declared.algorithm:
            field = next(
                (
                    name
                    for name in ("definition_id", "definition_revision", "definition_hash")
                    if getattr(actual.algorithm, name) != getattr(declared.algorithm, name)
                ),
                "parameters",
            )
            raise _sample_error(sample, location + f"/algorithm/{field}", "applied algorithm differs from the binding declaration")


def _validate_sample_catalog(sample: MeasurementSample, measurement: MeasurementDefinition, binding: SourceBindingDefinition, *, path: str) -> None:
    if binding.measurement_ref != sample.measurement_ref:
        raise _sample_error(sample, path + "/binding_ref", "binding must pin the sample's measurement definition")
    try:
        _validate_binding_compatibility(binding, measurement, path="")
    except ContractValidationError as error:
        raise _sample_error(sample, path + "/binding_ref", f"selected binding {error.path}: {error}") from error
    prefix = _expected_prefix(sample, binding.transforms, path)
    out_of_range, at_boundary = _check_normalization(sample, measurement, path)
    _check_transform_prefix(sample, prefix, path + "/applied_transforms")
    if sample.validity not in measurement.allowed_validity:
        raise _sample_error(sample, path + "/validity", "validity is not authorized by the measurement")
    for index, flag in enumerate(sample.quality):
        location = f"{path}/quality/{index}"
        if flag not in measurement.allowed_quality:
            raise _sample_error(sample, location, "quality flag is not authorized by the measurement")
        if flag == "out_of_declared_range" and not out_of_range:
            raise _sample_error(sample, location, "out-of-range flag requires a value outside the declared bounds")
        if flag == "saturated" and not at_boundary:
            raise _sample_error(sample, location, "saturation requires a value at a declared bound")
