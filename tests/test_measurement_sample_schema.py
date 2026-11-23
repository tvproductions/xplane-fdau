"""Independent shape and resource checks for measurement samples."""

from __future__ import annotations

import json
import unittest
from pathlib import Path
from typing import Any, override

from jsonschema import Draft202012Validator

from xplane_fdau.contracts.canonical_json import _encode_document

from .raw_observation_support import FAMILY as RAW_FAMILY
from .raw_observation_support import raw_observation_wire, uid

ROOT = Path(__file__).resolve().parents[1]
SCHEMAS = ROOT / "src/xplane_fdau/schemas"
FAMILY = "https://tvproductions.github.io/xplane-fdau/contracts/measurement-sample"
SCHEMA_NAME = "measurement-sample-v1.schema.json"
SCHEMA_ID = "https://tvproductions.github.io/xplane-fdau/schemas/" + SCHEMA_NAME
REQUIRED = set(
    [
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
        "observation_lineage",
        "derivation",
        "content_hash",
    ]
)
UNIT = {"kind": "unit", "quantity_id": "test.length", "unit_id": "test.metre"}
PAYLOAD = {
    "media_type": "application/octet-stream",
    "byte_length": 0,
    "sha256": "e" * 64,
    "storage_role": "test.raw",
    "retention_status": "retained",
}
ALGORITHM = {"definition_id": "test.algorithm", "definition_revision": 1, "definition_hash": "d" * 64, "parameters": {}}


def sample_wire() -> dict[str, Any]:
    """Make a synthetic shape vector with independently chosen pins."""
    raw = raw_observation_wire()
    timing = raw["timing"]
    assert isinstance(timing, dict)
    return {
        "contract_family": FAMILY,
        "schema_version": 1,
        "sample_id": uid(8),
        "producer": raw["producer"],
        "session_id": uid(3),
        "stream_id": uid(4),
        "epoch_id": uid(5),
        "sequence": 0,
        "measurement_ref": {"definition_id": "test.measurement", "definition_revision": 1, "definition_hash": "a" * 64},
        "binding_ref": {"definition_id": "test.binding", "definition_revision": 1, "definition_hash": "b" * 64},
        "evaluation_clock": timing["receipt_clock"],
        "evaluation_reading": {"clock_domain_id": uid(6), "value": 12_000_000},
        "normalization": {"kind": "succeeded", "value": {"representation": "real", "value": 1.0}, "unit": UNIT.copy()},
        "applied_transforms": [],
        "validity": "valid",
        "quality": [],
        "observation_lineage": [{"kind": "inline", "observation": raw}],
        "derivation": {"kind": "direct"},
        "content_hash": "c" * 64,
    }


def reference(family: str, number: int) -> dict[str, object]:
    return {"record_id": uid(number), "contract_family": family, "schema_version": 1, "content_hash": "f" * 64}


class MeasurementSampleSchemaTests(unittest.TestCase):
    @override
    def setUp(self) -> None:
        path = SCHEMAS / SCHEMA_NAME
        self.assertTrue(path.is_file(), "missing shipped measurement-sample schema")
        self.data = path.read_bytes()
        self.schema = json.loads(self.data)
        self.validator = Draft202012Validator(self.schema)

    def test_sample_schema_identity_and_shared_defs(self) -> None:
        self.assertEqual({"$schema", "$id", "title", "type", "$defs", "properties", "required", "unevaluatedProperties"}, set(self.schema))
        self.assertEqual(SCHEMA_ID, self.schema["$id"])
        self.assertEqual("https://json-schema.org/draft/2020-12/schema", self.schema["$schema"])
        self.assertEqual("object", self.schema["type"])
        self.assertIs(False, self.schema["unevaluatedProperties"])
        self.assertEqual(REQUIRED, set(self.schema["required"]))
        self.assertEqual(REQUIRED | {"freshness_age_ns"}, set(self.schema["properties"]))
        self.assertEqual(FAMILY, self.schema["properties"]["contract_family"]["const"])
        self.assertEqual(self.data, (ROOT / "docs/schemas" / SCHEMA_NAME).read_bytes())
        self.assertEqual(self.data, _encode_document(self.schema))
        Draft202012Validator.check_schema(self.schema)

        pending: list[object] = [self.schema]
        while pending:
            node = pending.pop()
            if isinstance(node, dict):
                self.assertNotIn("default", node)
                if "$ref" in node:
                    self.assertTrue(node["$ref"].startswith("#/$defs/"))
                pending.extend(node.values())
            elif isinstance(node, list):
                pending.extend(node)

        sample_defs = self.schema["$defs"]
        for family in ("raw-observation", "measurement-catalog", "source-binding-catalog"):
            sibling = json.loads((SCHEMAS / f"{family}-v1.schema.json").read_bytes())
            shared = sibling["$defs"].keys() & sample_defs.keys()
            with self.subTest(family=family):
                self.assertTrue(shared)
                for name in shared:
                    self.assertEqual(_encode_document(sibling["$defs"][name]), _encode_document(sample_defs[name]), name)
        raw = json.loads((SCHEMAS / "raw-observation-v1.schema.json").read_bytes())
        embedded = sample_defs["raw_observation"]
        for key in ("type", "properties", "required", "unevaluatedProperties"):
            self.assertEqual(raw[key], embedded[key])

    def test_sample_schema_variant_closure(self) -> None:
        sample = sample_wire()
        self.validator.validate(sample)
        payload = {"kind": "succeeded", "payload": PAYLOAD, "unit": {"kind": "unitless"}}
        absent = [
            {"kind": "absent", "reason": reason, "input_id": "test.input", "condition": "unavailable"}
            for reason in ("input_unusable", "normalization_not_attempted")
        ]
        absent.extend(
            (
                {"kind": "absent", "reason": "normalization_failed", "failed_step_id": "test.step"},
                {"kind": "absent", "reason": "not_applicable"},
            )
        )
        for normalization in (sample["normalization"], payload, *absent):
            self.validator.validate(dict(sample, normalization=normalization))
        for normalization in absent:
            self.assertFalse(self.validator.is_valid(dict(sample, normalization=dict(normalization, value=False))))
            self.assertFalse(self.validator.is_valid(dict(sample, normalization=dict(normalization, payload=PAYLOAD))))
            for key in normalization.keys() - {"kind"}:
                incomplete = {name: value for name, value in normalization.items() if name != key}
                self.assertFalse(self.validator.is_valid(dict(sample, normalization=incomplete)))

        lineage = {"kind": "reference", "observation_ref": reference(RAW_FAMILY, 1)}
        item = {"input_id": "test.parent", "sample_ref": reference(FAMILY, 9)}
        derivation = {"kind": "algorithm", "algorithm": ALGORITHM, "inputs": [item]}
        self.validator.validate(dict(sample, observation_lineage=[lineage], derivation=derivation, freshness_age_ns=0))
        inline = sample["observation_lineage"][0]["observation"]
        bad_documents = (
            {"normalization": dict(payload, unit=UNIT)},
            {"normalization": dict(payload, value={"representation": "boolean", "value": False})},
            {"normalization": {"kind": "succeeded", "payload": PAYLOAD}},
            {"observation_lineage": []},
            {"observation_lineage": [lineage] * 65536},
            {"observation_lineage": [dict(lineage, observation_ref=reference(FAMILY, 1))]},
            {"observation_lineage": [{"kind": "inline", "observation": dict(inline, extra=True)}]},
            {"observation_lineage": [{"kind": "inline", "observation": dict(inline, schema_version=2)}]},
            {"derivation": dict(derivation, inputs=[])},
            {"derivation": dict(derivation, inputs=[item] * 257)},
            {"derivation": dict(derivation, inputs=[dict(item, sample_ref=reference(RAW_FAMILY, 9))])},
            {"derivation": dict(derivation, kind="direct")},
            {"applied_transforms": [{"step_id": "test.step", "algorithm": ALGORITHM}] * 257},
            {"evaluation_clock": dict(sample["evaluation_clock"], kind="source")},
            {"freshness_age_ns": None},
            {"extra": False},
        )
        for patch in bad_documents:
            with self.subTest(field=next(iter(patch))):
                self.assertFalse(self.validator.is_valid(dict(sample, **patch)))
        for key in REQUIRED:
            with self.subTest(missing=key):
                self.assertFalse(self.validator.is_valid({name: value for name, value in sample.items() if name != key}))

    def test_runtime_and_schema_share_structural_constraints(self) -> None:
        from xplane_fdau.acquisition import dumps_measurement_sample_v1, loads_measurement_sample_v1
        from xplane_fdau.contracts import ContractHashError, ContractShapeError, ContractValidationError

        from .test_measurement_sample_io import signed

        document = sample_wire()
        accepted = signed(document)
        self.validator.validate(json.loads(accepted))
        self.assertEqual(accepted, dumps_measurement_sample_v1(loads_measurement_sample_v1(accepted)))
        for patch in (
            {"observation_lineage": []},
            {"observation_lineage": [{"kind": "reference", "observation_ref": reference(FAMILY, 1)}]},
            {"normalization": {"kind": "absent", "reason": "not_applicable", "value": False}},
            {"normalization": {"kind": "succeeded", "payload": PAYLOAD, "unit": UNIT}},
        ):
            with self.subTest(patch=patch):
                invalid = dict(document, **patch)
                self.assertFalse(self.validator.is_valid(invalid))
                with self.assertRaises((ContractShapeError, ContractValidationError)):
                    loads_measurement_sample_v1(signed(invalid))
        integer_token = dict(document, normalization=dict(document["normalization"], value={"representation": "real", "value": 1}))
        for value, encoded, error in (
            (document, json.dumps(document), ContractHashError),
            (integer_token, signed(integer_token), ContractShapeError),
            (
                dict(document, quality=["stale", "rounded"], validity="unknown"),
                signed(dict(document, quality=["stale", "rounded"], validity="unknown")),
                ContractValidationError,
            ),
        ):
            with self.subTest(error=error):
                self.validator.validate(value)
                with self.assertRaises(error):
                    loads_measurement_sample_v1(encoded)
