"""Shape and record-local validation for measurement frames."""

from __future__ import annotations

from collections.abc import Mapping
from typing import cast

from ..contracts._identity_validation import _counter, _sha256, _uuid
from ..contracts._timing_validation import _check as _check_timing
from ..contracts._timing_validation import _scalar as _timing_scalar
from ..contracts.errors import ContractShapeError, ContractValidationError
from ..contracts.values import _ordered_array, _scalar_check
from ..measurements._definition_validation import _fields, _required
from ._raw_validation import _FAMILY as _RAW_FAMILY
from ._raw_validation import _identity, _limitations, _null, _validate_raw_fields
from ._sample_validation import _FAMILY as _SAMPLE_FAMILY
from ._sample_validation import _mapping, _validate_sample_fields

_FAMILY = "https://tvproductions.github.io/xplane-fdau/contracts/measurement-frame"
_ORDER = (
    "contract_family",
    "schema_version",
    "frame_id",
    "producer",
    "session_id",
    "stream_id",
    "epoch_id",
    "sequence",
    "acquisition_clock",
    "acquisition_reading",
    "acquisition_utc",
    "acquisition_anchor",
    "samples",
    "observations",
    "limitations",
    "content_hash",
)
_OPTIONAL = ("acquisition_utc", "acquisition_anchor", "limitations")
_TIMING = {"acquisition_clock": "clock_domain", "acquisition_reading": "clock_reading", "acquisition_anchor": "clock_anchor"}
_UUID_FIELDS = ("frame_id", "session_id", "stream_id", "epoch_id")


def _frame_scalar(value: object, name: str, phase: int, *, path: str) -> None:
    _scalar_check(value, "integer" if name in ("schema_version", "sequence") else "string", min(phase, 1), path=path)
    if phase != 2:
        return
    if name in _UUID_FIELDS:
        _uuid(value, path=path)
    elif name == "sequence":
        _counter(value, path=path)
    elif name == "content_hash":
        _sha256(value, path=path)
    elif value != (1 if name == "schema_version" else _FAMILY):
        raise ContractValidationError("unsupported measurement frame family or version", path=path)


def _frame_timing(fields: Mapping[str, object], name: str, value: object, phase: int, *, path: str) -> None:
    timing = _mapping(value, path=path)
    expectations: dict[str, tuple[object, ...]] | None = None
    if phase == 2 and name == "acquisition_clock":
        producer = _mapping(fields["producer"], path="/producer")
        expectations = {path + "/kind": ("host_monotonic",), path + "/producer_instance_id": (producer["producer_instance_id"],)}
    elif phase == 2 and name == "acquisition_reading":
        clock = _mapping(fields["acquisition_clock"], path="/acquisition_clock")
        expectations = {path + "/clock_domain_id": (clock["clock_domain_id"],)}
    _check_timing(timing, _TIMING[name], phase, path=path, expectations=expectations)
    if phase == 2 and name == "acquisition_anchor":
        if timing["monotonic_reading"] != fields["acquisition_reading"]:
            raise ContractValidationError("anchor must describe the acquisition reading", path=path + "/monotonic_reading")
        if timing["utc"] != fields["acquisition_utc"]:
            raise ContractValidationError("anchor UTC must match acquisition UTC", path=path + "/utc")


def _sample_key(sample: Mapping[str, object], path: str) -> tuple[str, int, str, int, int, str]:
    measurement = _mapping(sample["measurement_ref"], path=path + "/measurement_ref")
    binding = _mapping(sample["binding_ref"], path=path + "/binding_ref")
    return (
        cast(str, measurement["definition_id"]),
        cast(int, measurement["definition_revision"]),
        cast(str, binding["definition_id"]),
        cast(int, binding["definition_revision"]),
        cast(int, sample["sequence"]),
        cast(str, sample["sample_id"]),
    )


def _require_local_observations(sample: Mapping[str, object], observation_ids: set[object], path: str) -> None:
    lineage_path = path + "/observation_lineage"
    for index, item in enumerate(_ordered_array(sample["observation_lineage"], path=lineage_path)):
        location = f"{lineage_path}/{index}"
        lineage = _mapping(item, path=location)
        if lineage["kind"] != "reference":
            raise ContractValidationError("frame sample lineage requires an observation reference", path=location + "/kind")
        ref = _mapping(lineage["observation_ref"], path=location + "/observation_ref")
        if ref["record_id"] not in observation_ids:
            raise ContractValidationError("frame observation reference names a missing UUID", path=location + "/observation_ref/record_id")


def _embedded_shape(item: Mapping[str, object], family: str, path: str) -> None:
    for name, expected in (("contract_family", family), ("schema_version", 1)):
        value = _required(item, name, path=path)
        if value is not None and (type(value) is not type(expected) or value != expected):
            raise ContractShapeError("incorrect embedded record envelope", path=f"{path}/{name}")


def _members(fields: Mapping[str, object], name: str, phase: int, *, wire: bool) -> None:
    if phase == 1 or (phase == 2 and name == "observations" and not wire):
        return
    path = "/" + name
    check_samples = name == "samples"
    validate = _validate_sample_fields if check_samples else _validate_raw_fields
    observation_ids: set[object] = set()
    if check_samples and phase == 2:
        observation_ids = {
            _mapping(raw, path=f"/observations/{index}")["observation_id"]
            for index, raw in enumerate(_ordered_array(fields["observations"], path="/observations"))
        }
    previous: tuple[str, int, str, int, int, str] | None = None
    for index, item in enumerate(_ordered_array(fields[name], path=path)):
        location = f"{path}/{index}"
        if wire and _null(item, phase, path=location):
            continue
        member = _mapping(item, path=location)
        if wire:
            if phase == 0:
                _embedded_shape(member, _SAMPLE_FAMILY if check_samples else _RAW_FAMILY, location)
            validate(member, phase, path=location, wire=True)
        if check_samples and phase == 2:
            key = _sample_key(member, location)
            if previous is not None and key < previous:
                raise ContractValidationError("frame samples must be in canonical semantic order", path=location)
            previous = key
            _require_local_observations(member, observation_ids, location)


def _validate_frame_fields(fields: Mapping[str, object], phase: int, *, wire: bool = False) -> None:
    """Validate one phase in semantic field order, keeping arrival order intact."""
    names = _ORDER if wire else _ORDER[:-1]
    for name in names:
        if name in _OPTIONAL and name not in fields:
            continue
        path = "/" + name
        value = _required(fields, name, path="")
        if _null(value, phase, path=path):
            continue
        if name == "producer":
            _identity(value, name, phase, path=path)
        elif name in _TIMING:
            if phase == 2 and name == "acquisition_anchor" and "acquisition_utc" not in fields:
                raise ContractValidationError("an acquisition anchor requires UTC", path="/acquisition_utc")
            _frame_timing(fields, name, value, phase, path=path)
        elif name == "acquisition_utc":
            _timing_scalar(value, "utc", phase, path=path)
            if phase == 2 and "acquisition_anchor" not in fields:
                raise ContractValidationError("acquisition UTC requires an anchor", path="/acquisition_anchor")
        elif name in ("samples", "observations"):
            _members(fields, name, phase, wire=wire)
        elif name == "limitations":
            _limitations(value, phase, path=path)
        else:
            _frame_scalar(value, name, phase, path=path)
    if phase == 0:
        _fields(fields, names, (), path="")
