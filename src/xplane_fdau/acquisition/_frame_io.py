"""Staged reading of a frame and its complete version-1 evidence records."""

from __future__ import annotations

import re
from typing import Any, cast

from ..bindings._definition_io import _binding_domain_tree, _plain
from ..contracts._content_hash import _record_content_hash
from ..contracts._json_parse import _parse_json_document
from ..contracts._timing_io import _construct as _construct_timing
from ..contracts.errors import ContractHashError, FDAUContractError
from ..contracts.provenance import ProducerIdentity
from ..contracts.timing import UtcInstant
from ._frame_validation import _FAMILY, _ORDER, _TIMING, _validate_frame_fields
from ._raw_io import _build_observation, _check_envelope, _identity, _root_fields, _verify_raw_observation_hash
from ._raw_io import _ordered_fields as _ordered_raw_fields
from ._sample_io import _build_sample, _check_shape_versions, _restore_sample_versions, _verify_hashes
from ._sample_io import _ordered_fields as _ordered_sample_fields
from .models import MeasurementFrame


def _frame_shape(root: dict[str, object]) -> dict[str, Any]:
    fields = cast(dict[str, Any], _plain(root))
    shadow = cast(dict[str, Any], _plain(fields, tokens=False))
    _check_shape_versions(fields, shadow)
    for name, restore_versions in (("samples", _restore_sample_versions), ("observations", _check_shape_versions)):
        original = fields.get(name)
        shaped = shadow.get(name)
        if isinstance(original, tuple) and isinstance(shaped, tuple):
            for record, record_shadow in zip(original, shaped, strict=True):
                restore_versions(record, record_shadow)
    _validate_frame_fields(shadow, 0, wire=True)
    return fields


def _ordered_frame(fields: dict[str, Any]) -> dict[str, object]:
    ordered: dict[str, object] = {}
    for name in _ORDER:
        if name not in fields:
            continue
        value = fields[name]
        if name == "samples" and value is not None:
            value = tuple(_ordered_sample_fields(item) for item in value)
        elif name == "observations" and value is not None:
            value = tuple(_ordered_raw_fields(item) for item in value)
        elif name == "producer" or name in _TIMING:
            value = _ordered_raw_fields(value, stem=_TIMING.get(name, name))
        ordered[name] = value
    return ordered


def _verify_frame_hashes(fields: dict[str, Any]) -> None:
    for index, sample in enumerate(fields["samples"]):
        _verify_hashes(sample, path=f"/samples/{index}")
    for index, raw in enumerate(fields["observations"]):
        _verify_raw_observation_hash(raw, path=f"/observations/{index}")
    declared = fields["content_hash"]
    if re.fullmatch(r"[0-9a-f]{64}", declared) and _record_content_hash(fields) != declared:
        raise ContractHashError("declared measurement frame hash differs from computed hash", path="/content_hash")


def _build_frame(fields: dict[str, Any]) -> MeasurementFrame:
    fields.pop("content_hash")
    fields["producer"] = ProducerIdentity(**fields["producer"])
    for name, stem in _TIMING.items():
        if name in fields:
            fields[name] = _construct_timing(fields[name], stem)
    if "acquisition_utc" in fields:
        fields["acquisition_utc"] = UtcInstant(value=fields["acquisition_utc"])
    fields["samples"] = tuple(_build_sample(sample) for sample in fields["samples"])
    fields["observations"] = tuple(_build_observation(raw) for raw in fields["observations"])
    return MeasurementFrame(**fields)


def _read_measurement_frame(data: str | bytes, *, source: str) -> MeasurementFrame:
    raw: object = None
    try:
        raw = _parse_json_document(data, source=source)
        root = _root_fields(raw, record="measurement frame")
        _check_envelope(root, family=_FAMILY)
        ordered = _ordered_frame(_frame_shape(root))
        fields = cast(dict[str, Any], _binding_domain_tree(ordered, path=""))
        _verify_frame_hashes(fields)
        _validate_frame_fields(fields, 2, wire=True)
        return _build_frame(fields)
    except FDAUContractError as error:
        raise type(error)(
            str(error),
            source=source,
            line=error.line,
            column=error.column,
            path=error.path,
            contract_family=_FAMILY,
            identity=_identity(raw, "frame_id"),
        ) from None
