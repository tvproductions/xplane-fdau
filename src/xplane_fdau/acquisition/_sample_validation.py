"""Phased shape and record-local validation for measurement samples."""

from __future__ import annotations

from collections.abc import Mapping
from typing import cast

from ..bindings._source_validation import _validate_ref_fields, _validate_unit_fields
from ..bindings.models import FailureCondition
from ..contracts._identity_validation import _counter, _identifier, _sha256, _uuid
from ..contracts._timing_validation import _check as _check_timing
from ..contracts.errors import ContractShapeError, ContractValidationError
from ..contracts.values import _ordered_array, _scalar_check
from ..measurements._definition_validation import _fields, _required
from ..measurements.models import QualityFlag, ValidityState
from ._raw_validation import _FAMILY as _RAW_FAMILY
from ._raw_validation import _closed, _identity, _nested_value, _null, _validate_raw_fields
from .models import NormalizedAbsentReason

_FAMILY = "https://tvproductions.github.io/xplane-fdau/contracts/measurement-sample"
_ORDER = (
    "contract_family",
    "schema_version",
    "sample_id",
    "producer",
    "session_id",
    "stream_id",
    "epoch_id",
    "sequence",
    "measurement_ref",
    "binding_ref",
    "evaluation_clock",
    "evaluation_reading",
    "normalization",
    "applied_transforms",
    "validity",
    "quality",
    "freshness_age_ns",
    "observation_lineage",
    "derivation",
    "content_hash",
)
_UUIDS = frozenset(("sample_id", "session_id", "stream_id", "epoch_id"))
_ABSENT = {
    "input_unusable": ("input_id", "condition"),
    "normalization_not_attempted": ("input_id", "condition"),
    "normalization_failed": ("failed_step_id",),
    "not_applicable": (),
}
_NORMALIZATION_FIELDS = ("value", "payload", "unit", "reason", "input_id", "condition", "failed_step_id")
_LINEAGE_FIELDS = {"inline": "observation", "reference": "observation_ref"}
_NONVALID = frozenset(("conversion_failed", "dropped", "orphaned", "out_of_declared_range", "read_error", "stale", "type_mismatch", "unavailable"))
_ABSENCE_FLAGS = frozenset(("dropped", "orphaned", "read_error", "unavailable"))
_INLINE_FLAGS = frozenset(("out_of_declared_range", "saturated"))
_VALIDITY = frozenset(item.value for item in ValidityState)
_QUALITY = frozenset(item.value for item in QualityFlag)
_CONDITIONS = frozenset(item.value for item in FailureCondition)
_REASONS = frozenset(item.value for item in NormalizedAbsentReason)


def _mapping(value: object, *, path: str) -> Mapping[str, object]:
    if not isinstance(value, Mapping):
        raise ContractShapeError("expected field mapping", path=path)
    return cast(Mapping[str, object], value)


def _tagged_property(fields: Mapping[str, object], key: str, selected: tuple[str, ...] | None, *, path: str) -> object:
    """Require selected fields and reject fields from another variant."""
    if selected is None:
        return fields.get(key)
    if key in selected:
        return _required(fields, key, path=path)
    if key in fields:
        raise ContractShapeError("irrelevant property for selected variant", path=f"{path}/{key}")
    return None


def _check_identifier(value: object, phase: int, *, path: str) -> None:
    _scalar_check(value, "string", min(phase, 1), path=path)
    if phase == 2:
        _identifier(value, path=path)


def _validate_applied_transform_fields(fields: Mapping[str, object], phase: int, *, path: str, failed_step: object = None) -> None:
    step = _required(fields, "step_id", path=path)
    _check_identifier(step, phase, path=path + "/step_id")
    if phase == 2 and step == failed_step:
        raise ContractValidationError("failed transform cannot be recorded as completed", path=path + "/step_id")
    _validate_ref_fields(_required(fields, "algorithm", path=path), phase, path=path + "/algorithm", algorithm=True)
    if phase == 0:
        _fields(fields, ("step_id", "algorithm"), (), path=path)


def _validate_record_ref(
    fields: Mapping[str, object],
    family: str,
    phase: int,
    *,
    path: str,
    current_sample: object = None,
    frame_observation_ids: set[object] | None = None,
) -> None:
    """Check the pinned record identity for its observation or parent role."""
    for name in ("record_id", "contract_family", "schema_version", "content_hash"):
        value = _required(fields, name, path=path)
        leaf = f"{path}/{name}"
        _scalar_check(value, "integer" if name == "schema_version" else "string", min(phase, 1), path=leaf)
        if phase == 0 and value is not None:
            if name == "contract_family" and value != family:
                raise ContractShapeError("unexpected referenced contract family", path=leaf)
            if name == "schema_version" and value != 1:
                raise ContractShapeError("unexpected referenced schema version", path=leaf)
        if phase == 2:
            if name == "record_id":
                identity = _uuid(value, path=leaf)
                if identity == current_sample:
                    raise ContractValidationError("sample cannot reference itself", path=leaf)
                if frame_observation_ids is not None and identity not in frame_observation_ids:
                    raise ContractValidationError("frame observation reference names a missing UUID", path=leaf)
            elif name == "content_hash":
                _sha256(value, path=leaf)
    if phase == 0:
        _fields(fields, ("record_id", "contract_family", "schema_version", "content_hash"), (), path=path)


def _validate_lineage_fields(
    fields: Mapping[str, object],
    phase: int,
    *,
    path: str,
    wire: bool = False,
    identities: set[str] | None = None,
    frame_observation_ids: set[object] | None = None,
) -> None:
    """Validate an inline observation or a pin at its position in the sample."""
    kind = _required(fields, "kind", path=path)
    _closed(kind, frozenset(_LINEAGE_FIELDS), phase, path=path + "/kind")
    if phase == 2 and frame_observation_ids is not None and kind != "reference":
        raise ContractValidationError("frame sample lineage requires an observation reference", path=path + "/kind")
    selected = None if kind is None else (_LINEAGE_FIELDS[cast(str, kind)],)
    for name in _LINEAGE_FIELDS.values():
        nested = _tagged_property(fields, name, selected, path=path)
        if name not in fields or _null(nested, phase, path=f"{path}/{name}"):
            continue
        location = f"{path}/{name}"
        child = _mapping(nested, path=location)
        if phase == 2 and identities is not None:
            leaf = "observation_id" if name == "observation" else "record_id"
            identity_path = f"{location}/{leaf}"
            identity = _uuid(child[leaf], path=identity_path)
            if identity in identities:
                raise ContractValidationError("duplicate observation lineage identity", path=identity_path)
            identities.add(identity)
        if name == "observation_ref":
            _validate_record_ref(child, _RAW_FAMILY, phase, path=location, frame_observation_ids=frame_observation_ids)
        elif wire:
            if phase == 0:
                for leaf, expected in (("contract_family", _RAW_FAMILY), ("schema_version", 1)):
                    field = _required(child, leaf, path=location)
                    if field is not None and (type(field) is not type(expected) or field != expected):
                        raise ContractShapeError("incorrect embedded raw observation envelope", path=f"{location}/{leaf}")
            _validate_raw_fields(child, phase, path=location, wire=True)
    if phase == 0:
        _fields(fields, ("kind", *_LINEAGE_FIELDS.values()), (), path=path)


def _normalization_variant(fields: Mapping[str, object], kind: object, phase: int, *, path: str) -> tuple[str, ...] | None:
    if kind == "succeeded":
        return ("value" if "value" in fields or "payload" not in fields else "payload", "unit")
    if kind != "absent":
        return None
    reason = _required(fields, "reason", path=path)
    _closed(reason, _REASONS, phase, path=path + "/reason")
    if reason is None:
        # A null reason leaves its subsidiary fields unresolved. Every
        # absent variant still forbids value, payload, and unit.
        present = (name for name in ("input_id", "condition", "failed_step_id") if name in fields)
        return ("reason", *present)
    return ("reason", *_ABSENT[cast(str, reason)])


def _validate_normalization_fields(fields: Mapping[str, object], phase: int, *, path: str) -> None:
    """Check the chosen value or absence variant without resolving a definition."""
    kind = _required(fields, "kind", path=path)
    _closed(kind, frozenset(("succeeded", "absent")), phase, path=path + "/kind")
    selected = _normalization_variant(fields, kind, phase, path=path)
    for name in _NORMALIZATION_FIELDS:
        value = _tagged_property(fields, name, selected, path=path)
        location = f"{path}/{name}"
        if name not in fields or _null(value, phase, path=location):
            continue
        if name in ("value", "payload"):
            _nested_value(value, name, phase, path=location)
        elif name == "unit":
            _validate_unit_fields(value, phase, path=location, numeric="payload" not in fields)
        elif name == "condition":
            _closed(value, _CONDITIONS, phase, path=location)
        elif name == "reason":
            if kind is None:
                _closed(value, _REASONS, phase, path=location)
        else:
            _check_identifier(value, phase, path=location)
    if phase == 0:
        _fields(fields, ("kind", *_NORMALIZATION_FIELDS), (), path=path)


def _validate_derivation_input_fields(
    fields: Mapping[str, object],
    phase: int,
    *,
    path: str,
    input_ids: set[object] | None = None,
    current_sample: object = None,
) -> None:
    identity = _required(fields, "input_id", path=path)
    _check_identifier(identity, phase, path=path + "/input_id")
    if phase == 2 and input_ids is not None:
        if identity in input_ids:
            raise ContractValidationError("duplicate derivation input identity", path=path + "/input_id")
        input_ids.add(identity)
    value = _required(fields, "sample_ref", path=path)
    if not _null(value, phase, path=path + "/sample_ref"):
        _validate_record_ref(_mapping(value, path=path + "/sample_ref"), _FAMILY, phase, path=path + "/sample_ref", current_sample=current_sample)
    if phase == 0:
        _fields(fields, ("input_id", "sample_ref"), (), path=path)


def _bounded_array(value: object, *, maximum: int, required: bool = False, path: str) -> list[object] | tuple[object, ...]:
    items = _ordered_array(value, path=path)
    if len(items) > maximum or (required and not items):
        raise ContractShapeError("array count outside permitted bounds", path=path)
    return items


def _derivation_inputs(value: object, phase: int, *, path: str, sample_id: object = None) -> None:
    """Keep parent input order while enforcing unique input identities and pins."""
    ids: set[object] = set()
    refs: set[tuple[object, ...]] = set()
    for index, item in enumerate(_bounded_array(value, maximum=256, required=True, path=path)):
        location = f"{path}/{index}"
        if _null(item, phase, path=location):
            continue
        fields = _mapping(item, path=location)
        _validate_derivation_input_fields(fields, phase, path=location, input_ids=ids, current_sample=sample_id)
        if phase != 2:
            continue
        ref = _mapping(fields["sample_ref"], path=location + "/sample_ref")
        pin = tuple(ref[name] for name in ("record_id", "contract_family", "schema_version", "content_hash"))
        if pin in refs:
            raise ContractValidationError("duplicate derivation parent reference", path=location + "/sample_ref")
        refs.add(pin)


def _validate_derivation_fields(fields: Mapping[str, object], phase: int, *, path: str, sample_id: object = None) -> None:
    kind = _required(fields, "kind", path=path)
    _closed(kind, frozenset(("direct", "algorithm")), phase, path=path + "/kind")
    names = ("algorithm", "inputs")
    selected = None if kind is None else names if kind == "algorithm" else ()
    for name in names:
        value = _tagged_property(fields, name, selected, path=path)
        location = f"{path}/{name}"
        if name not in fields or _null(value, phase, path=location):
            continue
        if name == "algorithm":
            _validate_ref_fields(value, phase, path=location, algorithm=True)
        else:
            _derivation_inputs(value, phase, path=location, sample_id=sample_id)
    if phase == 0:
        _fields(fields, ("kind", *names), (), path=path)


def _lineage(value: object, phase: int, *, path: str, wire: bool, frame_observation_ids: set[object] | None = None) -> None:
    identities: set[str] = set()
    for index, item in enumerate(_bounded_array(value, maximum=65535, required=True, path=path)):
        location = f"{path}/{index}"
        if _null(item, phase, path=location):
            continue
        fields = _mapping(item, path=location)
        _validate_lineage_fields(fields, phase, path=location, wire=wire, identities=identities, frame_observation_ids=frame_observation_ids)


def _validate_applied(value: object, fields: Mapping[str, object], phase: int, *, path: str) -> None:
    entries = _bounded_array(value, maximum=256, path=path)
    failed_step: object = None
    if phase == 2:
        normalization = _mapping(fields["normalization"], path=path.rsplit("/", 1)[0] + "/normalization")
        failed_step = normalization.get("failed_step_id")
        if entries and normalization["kind"] == "absent" and normalization["reason"] != "normalization_failed":
            raise ContractValidationError("absent normalization has no applied transforms", path=path)
    for index, item in enumerate(entries):
        location = f"{path}/{index}"
        if _null(item, phase, path=location):
            continue
        entry = _mapping(item, path=location)
        _validate_applied_transform_fields(entry, phase, path=location, failed_step=failed_step)


def _quality(value: object, fields: Mapping[str, object], phase: int, *, path: str) -> None:
    """Check flag order and validity compatibility at each flag's position."""
    if phase != 2:
        for index, item in enumerate(_ordered_array(value, path=path)):
            _closed(item, _QUALITY, phase, path=f"{path}/{index}")
        return
    flags = _ordered_array(value, path=path)
    normalization = _mapping(fields["normalization"], path=path.rsplit("/", 1)[0] + "/normalization")
    absent = normalization["kind"] == "absent"
    reason = normalization.get("reason")
    validity = fields["validity"]
    previous = ""
    for index, item in enumerate(flags):
        leaf = f"{path}/{index}"
        _closed(item, _QUALITY, phase, path=leaf)
        flag = cast(str, item)
        if flag <= previous:
            raise ContractValidationError("quality flags must be unique and lexically ordered", path=leaf)
        previous = flag
        if validity == "not_applicable" or (validity == "valid" and item in _NONVALID):
            raise ContractValidationError("quality flag incompatible with validity", path=leaf)
        if item in _ABSENCE_FLAGS and not absent:
            raise ContractValidationError("quality flag requires absent normalization", path=leaf)
        if item in _INLINE_FLAGS and "value" not in normalization:
            raise ContractValidationError("quality flag requires an inline normalized value", path=leaf)
        if item == "conversion_failed" and reason != "normalization_failed":
            raise ContractValidationError("conversion failure requires failed normalization", path=leaf)
    if absent and reason != "not_applicable" and not flags:
        raise ContractValidationError("absent normalization requires explanatory quality", path=path)
    if reason == "normalization_failed" and "conversion_failed" not in flags:
        raise ContractValidationError("failed normalization requires conversion_failed quality", path=path)


def _sample_clock(value: object, fields: Mapping[str, object], name: str, phase: int, *, path: str) -> None:
    """Require monotonic evaluation evidence within the declared clock domain."""
    stem = "clock_domain" if name == "evaluation_clock" else "clock_reading"
    expectations: dict[str, tuple[object, ...]] | None = None
    if phase == 2:
        if name == "evaluation_clock":
            expectations = {path + "/kind": ("host_monotonic",)}
        else:
            clock = _mapping(fields["evaluation_clock"], path=path.rsplit("/", 1)[0] + "/evaluation_clock")
            expectations = {path + "/clock_domain_id": (clock["clock_domain_id"],)}
    _check_timing(_mapping(value, path=path), stem, phase, path=path, expectations=expectations)


def _sample_scalar(value: object, name: str, phase: int, *, path: str) -> None:
    integer = name in ("schema_version", "sequence", "freshness_age_ns")
    _scalar_check(value, "integer" if integer else "string", min(phase, 1), path=path)
    if phase != 2:
        return
    if name in _UUIDS:
        _uuid(value, path=path)
    elif name in ("sequence", "freshness_age_ns"):
        _counter(value, path=path)
    elif name == "content_hash":
        _sha256(value, path=path)
    elif value != (1 if integer else _FAMILY):
        raise ContractValidationError("unsupported measurement sample family or version", path=path)


def _validate_sample_field(
    fields: Mapping[str, object],
    name: str,
    phase: int,
    *,
    path: str,
    wire: bool,
    frame_observation_ids: set[object] | None,
) -> None:
    value = fields[name]
    location = f"{path}/{name}"
    if _null(value, phase, path=location):
        return
    if name == "producer":
        _identity(value, name, phase, path=location)
    elif name in ("measurement_ref", "binding_ref"):
        _validate_ref_fields(value, phase, path=location)
    elif name in ("evaluation_clock", "evaluation_reading"):
        _sample_clock(value, fields, name, phase, path=location)
    elif name == "normalization":
        _validate_normalization_fields(_mapping(value, path=location), phase, path=location)
    elif name == "applied_transforms":
        _validate_applied(value, fields, phase, path=location)
    elif name == "validity":
        _closed(value, _VALIDITY, phase, path=location)
        if phase == 2:
            normalization = _mapping(fields["normalization"], path=path + "/normalization")
            if (value == "not_applicable") != (normalization.get("reason") == "not_applicable"):
                raise ContractValidationError("validity and not_applicable normalization must match", path=location)
            if value == "valid" and normalization["kind"] == "absent":
                raise ContractValidationError("valid sample requires succeeded normalization", path=location)
    elif name == "quality":
        _quality(value, fields, phase, path=location)
    elif name == "observation_lineage":
        _lineage(value, phase, path=location, wire=wire, frame_observation_ids=frame_observation_ids)
    elif name == "derivation":
        derivation = _mapping(value, path=location)
        if phase == 2 and derivation["kind"] == "algorithm":
            normalization = _mapping(fields["normalization"], path=path + "/normalization")
            if normalization["kind"] != "succeeded":
                raise ContractValidationError("algorithm derivation requires succeeded normalization", path=location + "/kind")
        _validate_derivation_fields(derivation, phase, path=location, sample_id=fields["sample_id"])
    else:
        _sample_scalar(value, name, phase, path=location)


def _validate_sample_fields(
    fields: Mapping[str, object],
    phase: int,
    *,
    path: str = "",
    wire: bool = False,
    frame_observation_ids: set[object] | None = None,
) -> None:
    """Validate one phase of a complete sample in semantic property order."""
    for name in _ORDER:
        if (name == "freshness_age_ns" and name not in fields) or (name == "content_hash" and not wire):
            continue
        _required(fields, name, path=path)
        _validate_sample_field(fields, name, phase, path=path, wire=wire, frame_observation_ids=frame_observation_ids)
    if phase == 0:
        _fields(fields, _ORDER if wire else _ORDER[:-1], (), path=path)
