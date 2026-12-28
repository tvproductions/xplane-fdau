"""References and content identities pinned to reviewed v1 documents."""

from __future__ import annotations

import dataclasses
import hashlib
import inspect
import json
import unittest
from pathlib import Path
from typing import Any, get_type_hints, override
from unittest.mock import patch

from xplane_fdau import canonical, measurements
from xplane_fdau.acquisition import loads_measurement_frame_v1, loads_measurement_sample_v1, loads_raw_observation_v1
from xplane_fdau.bindings import loads_source_binding_catalog_v1
from xplane_fdau.contracts import ContractShapeError, DefinitionRef, RecordRef
from xplane_fdau.measurements import loads_measurement_catalog_v1

from .test_measurement_definition_io import definition

VECTORS = Path(__file__).resolve().parents[1] / "tests/fixtures/contracts/v1/canonical"
LOADERS = (
    ("measurement_catalog", loads_measurement_catalog_v1, "b1778b9c7eb974c8b52cf3a4d0ea18f11338f55e4e2b5c3eea9a5ff819639366"),
    ("source_binding_catalog", loads_source_binding_catalog_v1, "d5d69356a00d583535462d4aaacf65eb01a1d350984a585fbffee373d2997860"),
    ("raw_observation", loads_raw_observation_v1, "64903f6b6d62750e6fb562eacb240b1efef76336f0b4ca44f41b1f3ab5941f83"),
    ("measurement_sample", loads_measurement_sample_v1, "c3acc8325e585867795357a593551e35616fd306be4a63603315b9edb2730786"),
    ("measurement_frame", loads_measurement_frame_v1, "e52b31206ef2ae8d59428b271a2fbaaee0fac9591afb54de544e9d1236608a81"),
)


def documents() -> tuple[Any, ...]:
    return tuple(read((VECTORS / (stem + ".json")).read_bytes()) for stem, read, _ in LOADERS)


def compact(fields: object) -> bytes:
    """Encode these small ASCII fixtures independently of the production projections."""
    return json.dumps(fields, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8") + b"\n"


class TrapType(type):
    @override
    def __hash__(cls) -> int:
        raise AssertionError("metaclass hash invoked")

    @override
    def __eq__(cls, other: object) -> bool:
        raise AssertionError("metaclass comparison invoked")


class Trap(metaclass=TrapType):
    @override
    def __getattribute__(self, name: str) -> Any:
        raise AssertionError("foreign lookup: " + name)


class Derived(measurements.MeasurementDefinition):
    pass


def traps() -> tuple[Any, ...]:
    return (Trap(), object.__new__(Derived), measurements.MeasurementDefinition, None, "text", [], ValueError(), {"content_hash": "a" * 64})


class CanonicalOperationsTests(unittest.TestCase):
    def test_definition_pins(self) -> None:
        entries = [catalog.definitions[0] for catalog in documents()[:2]]
        pins = (
            ("test.boolean", 1, "f54509db50da50bd1c72c59ed3b4ce736d97ff31c16cdc07e5790ccd55a745b9"),
            ("test.binding", 1, "e49b97539bfcc6653648c80be2422320ad4c9413de63ef0a5aeb81b3901be19f"),
        )
        for value, (key, revision, digest) in zip(entries, pins, strict=True):
            self.assertEqual(canonical.definition_ref(value), DefinitionRef(definition_id=key, definition_revision=revision, definition_hash=digest))
            self.assertEqual(canonical.compute_content_hash(value), digest)

    def test_record_pins(self) -> None:
        records = documents()[2:]
        pins = (
            (
                "00000000-0000-4000-8000-000000000001",
                "https://tvproductions.github.io/xplane-fdau/contracts/raw-observation",
                "64903f6b6d62750e6fb562eacb240b1efef76336f0b4ca44f41b1f3ab5941f83",
            ),
            (
                "00000000-0000-4000-8000-000000000008",
                "https://tvproductions.github.io/xplane-fdau/contracts/measurement-sample",
                "c3acc8325e585867795357a593551e35616fd306be4a63603315b9edb2730786",
            ),
            (
                "00000000-0000-4000-8000-000000000009",
                "https://tvproductions.github.io/xplane-fdau/contracts/measurement-frame",
                "e52b31206ef2ae8d59428b271a2fbaaee0fac9591afb54de544e9d1236608a81",
            ),
        )
        for value, (uid, family, digest) in zip(records, pins, strict=True):
            self.assertEqual(canonical.record_ref(value), RecordRef(record_id=uid, contract_family=family, schema_version=1, content_hash=digest))

    def test_seven_hashes(self) -> None:
        for stem, reader, digest in LOADERS:
            data = (VECTORS / (stem + ".json")).read_bytes()
            owned = reader(data)
            self.assertEqual(canonical.compute_content_hash(owned), digest)
            expected = data.replace(b'"content_hash":"' + digest.encode() + b'",', b"", 1)
            self.assertEqual(hashlib.sha256(expected).hexdigest(), digest)
        for catalog, stem, expected_sizes in zip(documents()[:2], LOADERS[:2], ((684, 730), (1115, 1164)), strict=True):
            raw = json.loads((VECTORS / (stem[0] + ".json")).read_bytes())
            entry = raw["definitions"][0]
            fields = dict(entry)
            digest = fields.pop("content_hash")
            envelope = compact({"contract_family": raw["contract_family"], "schema_version": 1, "definition": fields})
            self.assertEqual((len(compact(entry)), len(envelope)), expected_sizes)
            self.assertEqual(hashlib.sha256(envelope).hexdigest(), digest)
            self.assertEqual(canonical.compute_content_hash(catalog.definitions[0]), digest)
        first = documents()[0]
        updated = dataclasses.replace(first.definitions[0], title="Changed title")
        self.assertNotEqual(canonical.compute_content_hash(dataclasses.replace(first, definitions=(updated,))), canonical.compute_content_hash(first))

    def test_owned_construction(self) -> None:
        cls = measurements.MeasurementDefinition
        self.assertIs(cls, measurements.models.MeasurementDefinition)
        self.assertEqual(cls.__module__, "xplane_fdau.measurements.models")
        self.assertIn("class MeasurementDefinition:", inspect.getsource(cls))
        self.assertIs(get_type_hints(cls)["definition_id"], str)
        with patch("xplane_fdau.measurements.models._definition_content_hash", wraps=measurements.models._definition_content_hash) as observed:
            value = definition()
            observed.assert_called_once()
            for _ in range(2):
                self.assertEqual(canonical.compute_content_hash(value), canonical.definition_ref(value).definition_hash)
            observed.assert_called_once()

    def test_untrusted_types(self) -> None:
        for call in (canonical.definition_ref, canonical.record_ref, canonical.compute_content_hash):
            for value in traps():
                with self.assertRaises(ContractShapeError) as caught:
                    call(value)
                self.assertEqual(caught.exception.path, "")
        for value in documents():
            with self.assertRaises(ContractShapeError):
                canonical.definition_ref(value)
        for catalog in documents()[:2]:
            with self.assertRaises(ContractShapeError):
                canonical.record_ref(catalog)
            with self.assertRaises(ContractShapeError):
                canonical.record_ref(catalog.definitions[0])
