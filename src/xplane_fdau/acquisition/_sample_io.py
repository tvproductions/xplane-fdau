"""Staged reading of a version-1 measurement sample and its inline evidence."""

from __future__ import annotations

import re
from typing import Any, cast

from ..bindings._definition_io import _binding_domain_tree, _plain
from ..contracts._content_hash import _record_content_hash
from ..contracts._json_parse import _NumberToken, _parse_json_document
from ..contracts._timing_io import _construct as _construct_timing
from ..contracts._timing_validation import _LAYOUT as _TIMING_LAYOUT
from ..contracts._value_io import _construct as _construct_value
from ..contracts.errors import ContractHashError, FDAUContractError
from ..contracts.identity import AlgorithmRef, DefinitionRef, RecordRef
from ..contracts.provenance import ProducerIdentity
from ._raw_io import _build_observation, _check_envelope, _identity, _root_fields, _verify_raw_observation_hash
from ._raw_io import _ordered_fields as _ordered_raw_fields
from ._raw_validation import _IDENTITIES
from ._sample_validation import _FAMILY, _NORMALIZATION_FIELDS, _ORDER, _validate_sample_fields
from .models import AppliedTransform, Derivation, DerivationInput, MeasurementSample, Normalization, ObservationLineage

_DEFINITION_NAMES = ("definition_id", "definition_revision", "definition_hash")
_ORDERS = {
    "sample": _ORDER,
    "producer": tuple(name for name, _ in _IDENTITIES["producer"]),
    "definition_ref": _DEFINITION_NAMES,
    "algorithm": (*_DEFINITION_NAMES, "parameters"),
    "record_ref": ("record_id", "contract_family", "schema_version", "content_hash"),
    "normalization": ("kind", *_NORMALIZATION_FIELDS),
    "value": ("representation", "element_representation", "value"),
    "payload": ("media_type", "byte_length", "sha256", "storage_role", "retention_status"),
    "unit": ("kind", "quantity_id", "unit_id"),
    "applied_transforms": ("step_id", "algorithm"),
    "observation_lineage": ("kind", "observation", "observation_ref"),
    "derivation": ("kind", "algorithm", "inputs"),
    "inputs": ("input_id", "sample_ref"),
    **{stem: tuple(name for name, _, _ in members) for stem, members in _TIMING_LAYOUT.items()},
}
_STEMS = {
    "measurement_ref": "definition_ref",
    "binding_ref": "definition_ref",
    "observation_ref": "record_ref",
    "sample_ref": "record_ref",
    "evaluation_clock": "clock_domain",
    "evaluation_reading": "clock_reading",
}


def _check_shape_versions(fields: object, shadow: object) -> None:
    """Restore exact v1 digits at record roles in the type-only shadow."""
    if type(fields) is not dict or type(shadow) is not dict:
        return
    fields = cast(dict[str, object], fields)
    shadow = cast(dict[str, object], shadow)
    version = fields.get("schema_version")
    if isinstance(version, _NumberToken) and not version.is_real and version.text == "1":
        shadow["schema_version"] = 1


def _check_array_versions(original: object, shadow: object, names: tuple[str, ...]) -> None:
    if type(original) is not tuple or type(shadow) is not tuple:
        return
    for entry, shape in zip(original, shadow, strict=True):
        if type(entry) is dict and type(shape) is dict:
            for name in names:
                _check_shape_versions(entry.get(name), shape.get(name))


def _restore_sample_versions(fields: object, shadow: object) -> None:
    """Retain lexical version checks when a sample is nested in a frame."""
    if type(fields) is not dict or type(shadow) is not dict:
        return
    fields = cast(dict[str, object], fields)
    shadow = cast(dict[str, object], shadow)
    _check_shape_versions(fields, shadow)
    _check_array_versions(fields.get("observation_lineage"), shadow.get("observation_lineage"), ("observation", "observation_ref"))
    derivation = fields.get("derivation")
    shadow_derivation = shadow.get("derivation")
    if type(derivation) is dict and type(shadow_derivation) is dict:
        _check_array_versions(derivation.get("inputs"), shadow_derivation.get("inputs"), ("sample_ref",))


def _shape_fields(root: dict[str, object]) -> dict[str, object]:
    """Check the complete document's shape using shadows of lexical number tokens."""
    fields = cast(dict[str, object], _plain(root))
    shadow = cast(dict[str, object], _plain(fields, tokens=False))
    _restore_sample_versions(fields, shadow)
    _validate_sample_fields(shadow, 0, wire=True)
    return fields


def _ordered_fields(value: object, stem: str = "sample") -> object:
    """Keep semantic order, with parameter subtrees already lexical from _plain."""
    if stem == "observation":
        return _ordered_raw_fields(value)
    if stem == "parameters":
        return value
    if type(value) is tuple:
        return tuple(_ordered_fields(item, stem) for item in value)
    if type(value) is dict:
        fields = cast(dict[str, object], value)
        return {name: _ordered_fields(fields[name], _STEMS.get(name, name)) for name in _ORDERS[stem] if name in fields}
    return value


def _verify_hashes(fields: dict[str, Any], *, path: str = "") -> None:
    """Check each inline observation digest before the enclosing sample digest."""
    for index, lineage in enumerate(fields["observation_lineage"]):
        if lineage["kind"] == "inline":
            _verify_raw_observation_hash(lineage["observation"], path=f"{path}/observation_lineage/{index}/observation")
    declared = fields["content_hash"]
    if re.fullmatch(r"[0-9a-f]{64}", declared) and _record_content_hash(fields) != declared:
        raise ContractHashError("declared measurement sample hash differs from computed hash", path=path + "/content_hash")


def _build_normalization(fields: dict[str, Any]) -> Normalization:
    for field, stem in (("value", "inline_value"), ("payload", "payload_reference"), ("unit", "unit_spec")):
        if field in fields:
            fields[field] = _construct_value(fields[field], stem)
    return Normalization(**fields)


def _build_lineage(fields: dict[str, Any]) -> ObservationLineage:
    if fields["kind"] == "inline":
        return ObservationLineage(kind="inline", observation=_build_observation(fields["observation"]))
    return ObservationLineage(kind="reference", observation_ref=RecordRef(**fields["observation_ref"]))


def _build_derivation(fields: dict[str, Any]) -> Derivation:
    if fields["kind"] == "direct":
        return Derivation(kind="direct")
    inputs = tuple(DerivationInput(input_id=item["input_id"], sample_ref=RecordRef(**item["sample_ref"])) for item in fields["inputs"])
    return Derivation(kind="algorithm", algorithm=AlgorithmRef(**fields["algorithm"]), inputs=inputs)


def _build_sample(fields: dict[str, Any]) -> MeasurementSample:
    """Construct the owned values after every wire validation phase has passed."""
    fields.pop("content_hash")
    fields["producer"] = ProducerIdentity(**fields["producer"])
    fields["measurement_ref"] = DefinitionRef(**fields["measurement_ref"])
    fields["binding_ref"] = DefinitionRef(**fields["binding_ref"])
    fields["evaluation_clock"] = _construct_timing(fields["evaluation_clock"], "clock_domain")
    fields["evaluation_reading"] = _construct_timing(fields["evaluation_reading"], "clock_reading")
    fields["normalization"] = _build_normalization(fields["normalization"])
    fields["applied_transforms"] = tuple(
        AppliedTransform(step_id=item["step_id"], algorithm=AlgorithmRef(**item["algorithm"])) for item in fields["applied_transforms"]
    )
    fields["observation_lineage"] = tuple(_build_lineage(item) for item in fields["observation_lineage"])
    fields["derivation"] = _build_derivation(fields["derivation"])
    return MeasurementSample(**fields)


def _read_measurement_sample(data: str | bytes, *, source: str) -> MeasurementSample:
    raw: object = None
    try:
        raw = _parse_json_document(data, source=source)
        root = _root_fields(raw, record="measurement sample")
        _check_envelope(root, family=_FAMILY)
        ordered = _ordered_fields(_shape_fields(root))
        fields = cast(dict[str, Any], _binding_domain_tree(ordered, path=""))
        _verify_hashes(fields)
        _validate_sample_fields(fields, 2, wire=True)
        return _build_sample(fields)
    except FDAUContractError as error:
        raise type(error)(
            str(error),
            source=source,
            line=error.line,
            column=error.column,
            path=error.path,
            contract_family=_FAMILY,
            identity=_identity(raw, "sample_id"),
        ) from None
