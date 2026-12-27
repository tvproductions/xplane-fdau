"""Read a v1 manifest and snapshot its inputs before dispatch."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from ..contracts._identity_validation import _identifier
from ..contracts.canonical_json import _encode_document

FAMILIES = (
    "https://tvproductions.github.io/xplane-fdau/contracts/measurement-catalog",
    "https://tvproductions.github.io/xplane-fdau/contracts/source-binding-catalog",
    "https://tvproductions.github.io/xplane-fdau/contracts/raw-observation",
    "https://tvproductions.github.io/xplane-fdau/contracts/measurement-sample",
    "https://tvproductions.github.io/xplane-fdau/contracts/measurement-frame",
)
ERROR_NAMES = frozenset(
    ["ContractParseError", "ContractShapeError", "ContractValidationError", "CanonicalJSONError", "UnsupportedContractVersionError", "ContractHashError"]
)
_COMMON = frozenset(("case_id", "requirement_id", "contract_family", "schema_version", "disposition", "input_resource"))
_ANSWERS = {
    "accepted": {"canonical_resource", "canonical_sha256"},
    "canonical": {"canonical_resource", "canonical_sha256"},
    "rejected": {"expected_error_class", "expected_path"},
}


class CorpusError(ValueError):
    """The requested corpus cannot be read as a v1 suite."""


@dataclass(frozen=True, slots=True)
class _Input:
    case_id: str
    requirement_id: str
    contract_family: str
    disposition: str
    input_resource: str
    input_bytes: bytes


@dataclass(frozen=True, slots=True)
class Success(_Input):
    """A loadable input with an explicit byte and digest oracle."""

    canonical_resource: str
    canonical_sha256: str
    canonical_bytes: bytes


@dataclass(frozen=True, slots=True)
class Rejection(_Input):
    """A negative case with an exact leaf error and JSON Pointer."""

    expected_error_class: str
    expected_path: str


type Case = Success | Rejection


def _check(condition: bool, field: str) -> None:
    if not condition:
        raise CorpusError(f"invalid corpus field: {field}")


def _object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    _check(len(result) == len(pairs), "duplicate key")
    return result


def _version(value: object) -> None:
    _check(type(value) is int and value == 1, "version")


def _entries(payload: bytes) -> list[dict[str, Any]]:
    data = json.loads(payload.decode("utf-8"), object_pairs_hook=_object)
    if not isinstance(data, dict) or data.keys() != {"corpus_schema_version", "cases"}:
        raise CorpusError("invalid manifest properties")
    _version(data["corpus_schema_version"])
    cases = data["cases"]
    if not isinstance(cases, list) or not cases or not all(isinstance(item, dict) for item in cases):
        raise CorpusError("expected a nonempty list of cases")
    _check(_encode_document(data) == payload, "canonical manifest")
    return cases


def _metadata(entry: dict[str, Any], previous: str) -> None:
    disposition = entry.get("disposition")
    if not isinstance(disposition, str) or disposition not in _ANSWERS:
        raise CorpusError("unknown case disposition")
    _check(entry.keys() == _COMMON | _ANSWERS[disposition], "case properties")
    _version(entry["schema_version"])
    for key, value in entry.items():
        if key != "schema_version" and type(value) is not str:
            raise CorpusError(f"expected text for {key}")
    identity = _identifier(entry["case_id"], path="/case_id")
    _check(identity.startswith("test.") and identity > previous, "case_id")
    _identifier(entry["requirement_id"], path="/requirement_id")
    _check(entry["contract_family"] in FAMILIES, "contract_family")


class _Resources:
    """Keep each fixture stable throughout one invocation."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.cache: dict[str, bytes] = {}
        self.inputs: set[tuple[int, int]] = set()
        self.digests: dict[str, str] = {}

    def read(self, name: str, folder: str, *, input_file: bool = False) -> bytes:
        parts = name.split("/")
        if len(parts) < 2 or parts[0] != folder or "\\" in name or ":" in name:
            raise CorpusError(f"invalid resource path: {name!r}")
        path = self.root
        for part in parts:
            if part in ("", ".", "..") or part.endswith((" ", ".")):
                raise CorpusError(f"invalid resource segment: {part!r}")
            path = path / part
            if path.is_symlink() or path.is_junction():
                raise CorpusError(f"linked resource: {name}")
        if not path.resolve(strict=True).is_relative_to(self.root) or not path.is_file():
            raise CorpusError(f"expected a regular resource: {name}")
        if input_file:
            stat = path.stat()
            key = (stat.st_dev, stat.st_ino)
            _check(key not in self.inputs, "duplicate input")
            self.inputs.add(key)
        if name not in self.cache:
            self.cache[name] = path.read_bytes()
        return self.cache[name]

    def case(self, entry: dict[str, Any]) -> Case:
        name = entry["input_resource"]
        disposition = entry["disposition"]
        body = self.read(name, disposition, input_file=True)
        common = (entry["case_id"], entry["requirement_id"], entry["contract_family"], disposition, name, body)
        if disposition == "rejected":
            error = entry["expected_error_class"]
            path = entry["expected_path"]
            _check(error in ERROR_NAMES, "expected_error_class")
            _check((path == "" or path.startswith("/")) and re.search(r"~(?![01])", path) is None, "expected_path")
            return Rejection(*common, error, path)
        target = entry["canonical_resource"]
        digest = entry["canonical_sha256"]
        _check(re.fullmatch(r"[0-9a-f]{64}", digest) is not None, "canonical_sha256")
        _check(self.digests.setdefault(target, digest) == digest, "shared digest")
        return Success(*common, target, digest, self.read(target, "canonical"))


def read_manifest(path: Path) -> tuple[Case, ...]:
    """Validate one closed manifest before any family loader runs."""
    try:
        if not path.is_file():
            raise CorpusError("expected a manifest file")
        entries = _entries(path.read_bytes())
        resources = _Resources(path.resolve(strict=True).parent)
        cases: list[Case] = []
        previous = ""
        for entry in entries:
            _metadata(entry, previous)
            item = resources.case(entry)
            previous = item.case_id
            cases.append(item)
        return tuple(cases)
    except CorpusError:
        raise
    except (OSError, ValueError, OverflowError, RuntimeError) as error:
        raise CorpusError(str(error)) from error
