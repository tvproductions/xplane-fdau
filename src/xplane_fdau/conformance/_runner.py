"""Compare v1 family wire behavior to fixed expectations."""

from __future__ import annotations

import unicodedata
from collections.abc import Callable
from hashlib import sha256
from pathlib import Path
from typing import Protocol

from .. import __version__, acquisition, bindings, measurements
from ..contracts.canonical_json import _encode_document
from ..contracts.errors import (
    CanonicalJSONError,
    ContractHashError,
    ContractParseError,
    ContractShapeError,
    ContractValidationError,
    UnsupportedContractVersionError,
)
from ._manifest import FAMILIES, Case, CorpusError, Rejection, Success, read_manifest


class _Reader[T](Protocol):
    def __call__(self, data: bytes, /, *, source: str) -> T: ...


def _codec[T](load: _Reader[T], dump: Callable[[T], bytes]) -> Callable[[Case], bytes]:
    def round_trip(case: Case) -> bytes:
        return dump(load(case.input_bytes, source=case.input_resource))

    return round_trip


_CODECS = {
    FAMILIES[0]: _codec(measurements.loads_measurement_catalog_v1, measurements.dumps_measurement_catalog_v1),
    FAMILIES[1]: _codec(bindings.loads_source_binding_catalog_v1, bindings.dumps_source_binding_catalog_v1),
    FAMILIES[2]: _codec(acquisition.loads_raw_observation_v1, acquisition.dumps_raw_observation_v1),
    FAMILIES[3]: _codec(acquisition.loads_measurement_sample_v1, acquisition.dumps_measurement_sample_v1),
    FAMILIES[4]: _codec(acquisition.loads_measurement_frame_v1, acquisition.dumps_measurement_frame_v1),
}

_OBSERVED = (
    ContractParseError,
    ContractShapeError,
    ContractValidationError,
    CanonicalJSONError,
    UnsupportedContractVersionError,
    ContractHashError,
)


def _matches_bytes(case: Success, data: bytes, digest: str) -> bool:
    if case.disposition == "canonical" and case.input_bytes != data:
        return False
    return data == case.canonical_bytes and digest == case.canonical_sha256


def _error_result(result: dict[str, str], name: str, path: str) -> dict[str, str]:
    """Keep the exact pointer unless a malformed property is outside canonical text."""
    failure = dict(result, result="failed", actual_error_class=name, actual_path=path)
    # No valid v1 golden pointer can equal this token. Report its containing
    # object and preserve the escaped spelling without silently normalizing it.
    if path.isascii():
        return failure
    tokens = path.split("/")
    for index, token in enumerate(tokens):
        if not unicodedata.is_normalized("NFC", token) or any(0xD800 <= ord(c) <= 0xDFFF for c in token):
            failure["actual_path"] = "/".join(tokens[:index])
            failure["diagnostic"] = "Noncanonical pointer: " + path.encode("ascii", "backslashreplace").decode("ascii")[:990]
            break
    return failure


def _observe(case: Case) -> dict[str, str]:
    result = {"case_id": case.case_id, "result": "passed"}
    try:
        emitted = _CODECS[case.contract_family](case)
    except _OBSERVED as error:
        name = type(error).__name__
        if isinstance(case, Rejection) and (name, error.path) == (case.expected_error_class, case.expected_path):
            return result
        return _error_result(result, name, error.path)
    digest = sha256(emitted).hexdigest()
    if isinstance(case, Success) and _matches_bytes(case, emitted, digest):
        return result
    return dict(result, result="failed", actual_sha256=digest)


def run_manifest(path: Path) -> tuple[int, bytes]:
    """Run a complete corpus and return the process status and exact protocol bytes."""
    try:
        cases = read_manifest(path)
    except CorpusError:
        return 2, b""
    results = [_observe(item) for item in cases]
    report = {"protocol_version": 1, "implementation_id": "xplane_fdau.python", "implementation_version": __version__, "results": results}
    return int(any(row["result"] == "failed" for row in results)), _encode_document(report)
