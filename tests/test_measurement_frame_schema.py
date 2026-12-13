"""Version-1 frame schema parity with the independently signed wire fixture."""

from __future__ import annotations

import copy
import json
import unittest
from pathlib import Path
from typing import override

from jsonschema import Draft202012Validator

from xplane_fdau.acquisition import loads_measurement_frame_v1
from xplane_fdau.contracts import ContractHashError, ContractShapeError, ContractValidationError

from .measurement_frame_support import FAMILY, SCHEMA_NAME, frame_wire, sign
from .raw_observation_support import independent_bytes, raw_observation_wire

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "src/xplane_fdau/schemas"
META = "https://json-schema.org/draft/2020-12/schema"
IDENTITY = "https://tvproductions.github.io/xplane-fdau/schemas/" + SCHEMA_NAME
OPTIONAL = {"acquisition_utc", "acquisition_anchor", "limitations"}
REQUIRED = {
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
    "samples",
    "observations",
    "content_hash",
}


class MeasurementFrameSchemaTests(unittest.TestCase):
    @override
    def setUp(self) -> None:
        path = SCHEMAS / SCHEMA_NAME
        self.assertTrue(path.is_file(), "missing shipped frame schema")
        self.data = path.read_bytes()
        self.schema = json.loads(self.data)
        self.validator = Draft202012Validator(self.schema)

    def test_frame_schema_identity_and_nested_shared_defs(self) -> None:
        self.assertEqual({"$schema", "$id", "title", "type", "$defs", "properties", "required", "unevaluatedProperties"}, self.schema.keys())
        self.assertEqual(
            (META, IDENTITY, "object", False), (self.schema["$schema"], self.schema["$id"], self.schema["type"], self.schema["unevaluatedProperties"])
        )
        self.assertEqual(FAMILY, self.schema["properties"]["contract_family"]["const"])
        self.assertEqual(REQUIRED, set(self.schema["required"]))
        self.assertEqual(REQUIRED | OPTIONAL, self.schema["properties"].keys())
        self.assertEqual(self.data, (ROOT / "docs/schemas" / SCHEMA_NAME).read_bytes())
        self.assertEqual(self.data, independent_bytes(self.schema))
        Draft202012Validator.check_schema(self.schema)
        nodes: list[object] = [self.schema]
        while nodes:
            node = nodes.pop()
            if isinstance(node, dict):
                self.assertNotIn("default", node)
                if "$ref" in node:
                    self.assertTrue(node["$ref"].startswith("#/$defs/"))
                nodes.extend(node.values())
            elif isinstance(node, list):
                nodes.extend(node)
        for family in ("raw-observation", "measurement-sample", "measurement-catalog", "source-binding-catalog"):
            with self.subTest(family=family):
                record = json.loads((SCHEMAS / f"{family}-v1.schema.json").read_bytes())
                shared = self.schema["$defs"].keys() & record["$defs"].keys()
                self.assertTrue(shared)
                for name in shared:
                    self.assertEqual(record["$defs"][name], self.schema["$defs"][name], name)

    def test_frame_schema_enforces_only_the_declared_shape(self) -> None:
        complete = frame_wire()
        empty = {name: value for name, value in complete.items() if name not in OPTIONAL} | {"samples": [], "observations": []}
        sign(empty)
        for valid in (complete, empty):
            self.validator.validate(valid)
            self.assertEqual(valid["content_hash"], loads_measurement_frame_v1(independent_bytes(valid)).content_hash)
        for name in ("samples", "observations"):
            missing = {field: value for field, value in empty.items() if field != name}
            self.assertFalse(self.validator.is_valid(missing))
            with self.assertRaises(ContractShapeError) as raised:
                loads_measurement_frame_v1(independent_bytes(missing))
            self.assertEqual("/" + name, raised.exception.path)
            for field, value in (("unknown", 0), ("contract_family", FAMILY), ("schema_version", 2), ("content_hash", None)):
                changed = copy.deepcopy(complete)
                changed[name][0][field] = value
                self.assertFalse(self.validator.is_valid(changed), (name, field))
            # Exercise the declared bound without asking the validator to walk
            # 65,536 deliberately incomplete record objects.
            length = Draft202012Validator({"maxItems": self.schema["properties"][name]["maxItems"]})
            self.assertTrue(length.is_valid([None] * 65535))
            self.assertFalse(length.is_valid([None] * 65536))
        changed = copy.deepcopy(complete)
        changed["samples"][0]["observation_lineage"] = [{"kind": "inline", "observation": raw_observation_wire()}]
        self.assertFalse(self.validator.is_valid(changed))
        changed = copy.deepcopy(complete)
        changed["acquisition_clock"]["kind"] = "source"
        self.assertFalse(self.validator.is_valid(changed))

    def test_shape_does_not_validate_hash_order_or_membership(self) -> None:
        complete = frame_wire()
        for doc, error, pointer in (
            (dict(complete, content_hash="0" * 64), ContractHashError, "/content_hash"),
            (sign(dict(complete, samples=list(reversed(complete["samples"])))), ContractValidationError, "/samples/1"),
            (
                sign(dict(complete, observations=complete["observations"][1:])),
                ContractValidationError,
                "/samples/0/observation_lineage/0/observation_ref/record_id",
            ),
        ):
            self.validator.validate(doc)
            with self.assertRaises(error) as raised:
                loads_measurement_frame_v1(independent_bytes(doc))
            self.assertEqual(pointer, raised.exception.path)
