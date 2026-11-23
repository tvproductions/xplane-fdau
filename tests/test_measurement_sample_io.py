"""Staged wire and stream checks for measurement samples."""

from __future__ import annotations

import io
import json
import unittest
from copy import deepcopy
from hashlib import sha256
from typing import Any, cast
from unittest.mock import patch

from xplane_fdau.acquisition import (
    MeasurementSample,
    Normalization,
    RawObservation,
    dump_measurement_sample_v1,
    dumps_measurement_sample_v1,
    load_measurement_sample_v1,
    loads_measurement_sample_v1,
)
from xplane_fdau.contracts import (
    CanonicalJSONError,
    ContractHashError,
    ContractParseError,
    ContractShapeError,
    ContractValidationError,
    FDAUContractError,
    UnsupportedContractVersionError,
)

from .raw_observation_support import FAMILY as RAW_FAMILY
from .raw_observation_support import independent_bytes, uid
from .test_measurement_sample_schema import ALGORITHM, FAMILY, PAYLOAD, reference, sample_wire


def signed(document: dict[str, Any]) -> bytes:
    """Compute a fresh test digest for the ASCII fixtures."""
    preimage = {key: value for key, value in document.items() if key != "content_hash"}
    return independent_bytes(dict(preimage, content_hash=sha256(independent_bytes(preimage)).hexdigest()))


def signed_dict(document: dict[str, Any]) -> dict[str, Any]:
    return json.loads(signed(document))


class MeasurementSampleIOTests(unittest.TestCase):
    def test_round_trip_and_independent_preimage(self) -> None:
        document = sample_wire()
        data = signed(document)
        value = loads_measurement_sample_v1(data)
        self.assertEqual("c3acc8325e585867795357a593551e35616fd306be4a63603315b9edb2730786", value.content_hash)
        self.assertTrue(data.endswith(b"\n"))
        self.assertIn(b'"representation":"real","value":1.0', data)
        self.assertEqual(data, dumps_measurement_sample_v1(value))
        self.assertEqual(data, dumps_measurement_sample_v1(loads_measurement_sample_v1(json.dumps(json.loads(data), indent=2))))
        self.assertNotIn("freshness_age_ns", json.loads(data))
        self.assertEqual(0, loads_measurement_sample_v1(signed(dict(document, freshness_age_ns=0))).freshness_age_ns)

        lineage = [{"kind": "reference", "observation_ref": reference(RAW_FAMILY, number)} for number in (20, 10)]
        derivation = {
            "kind": "algorithm",
            "algorithm": ALGORITHM,
            "inputs": [{"input_id": name, "sample_ref": reference(FAMILY, number)} for name, number in (("test.z", 13), ("test.a", 12))],
        }
        for fields in (
            {"normalization": {"kind": "succeeded", "payload": PAYLOAD, "unit": {"kind": "unitless"}}, "derivation": derivation},
            {"normalization": {"kind": "absent", "reason": "not_applicable"}, "validity": "not_applicable"},
            {
                "normalization": {"kind": "absent", "reason": "normalization_failed", "failed_step_id": "test.failed"},
                "validity": "invalid",
                "quality": ["conversion_failed"],
                "applied_transforms": [{"step_id": "test.completed", "algorithm": ALGORITHM}],
            },
            *(
                {
                    "normalization": {"kind": "absent", "reason": reason, "input_id": "test.input", "condition": "unavailable"},
                    "validity": "unknown",
                    "quality": ["unavailable"],
                }
                for reason in ("input_unusable", "normalization_not_attempted")
            ),
        ):
            case = signed(dict(document, observation_lineage=lineage, **fields))
            loaded = loads_measurement_sample_v1(case)
            self.assertEqual(case, dumps_measurement_sample_v1(loaded))
            self.assertEqual(tuple(uid(number) for number in (20, 10)), tuple(item.observation_ref.record_id for item in cast(Any, loaded.observation_lineage)))
            if "derivation" in fields:
                self.assertEqual(("test.z", "test.a"), tuple(item.input_id for item in cast(Any, loaded.derivation.inputs)))

    def test_rehashed_parent_cannot_hide_bad_inline_observation(self) -> None:
        document = signed_dict(sample_wire())
        raw = document["observation_lineage"][0]["observation"]
        raw["resource_id"] = "test/changed"
        for data in (independent_bytes(document), signed(document)):
            with self.assertRaises(ContractHashError) as raised:
                loads_measurement_sample_v1(data, source="sample-evidence")
            self.assertEqual("/observation_lineage/0/observation/content_hash", raised.exception.path)
            self.assertEqual((FAMILY, uid(8), "sample-evidence"), (raised.exception.contract_family, raised.exception.identity, raised.exception.source))
        document["observation_lineage"][0]["observation"] = signed_dict(raw)
        with self.assertRaises(ContractHashError) as raised:
            loads_measurement_sample_v1(independent_bytes(document))
        self.assertEqual("/content_hash", raised.exception.path)
        loads_measurement_sample_v1(signed(document))

    def test_nested_phases_and_construction_barrier(self) -> None:
        clean = sample_wire()
        raw = clean["observation_lineage"][0]["observation"]
        deep: dict[str, object] = {}
        for _ in range(32):
            deep = {"test.level": deep}
        transforms = [{"step_id": "test.step", "algorithm": dict(ALGORITHM, parameters=deep)}]
        overflow = dict(clean, sequence=1 << 63)
        bad_raw = deepcopy(clean["observation_lineage"])
        bad_raw[0]["observation"]["source_generation"] = 1 << 63
        broken_nested = independent_bytes(overflow).replace(b'"resource_id":"test/source"', b'"resource_id":"test/source","resource_id":"duplicate"')
        semantic_raw = signed_dict(dict(raw, status="unavailable"))
        with (
            patch.object(MeasurementSample, "__init__", side_effect=AssertionError("constructed sample")),
            patch.object(RawObservation, "__init__", side_effect=AssertionError("constructed nested raw")),
            patch.object(Normalization, "__init__", side_effect=AssertionError("constructed normalization")),
        ):
            cases = (
                (broken_nested, ContractParseError, "/observation_lineage/0/observation/resource_id"),
                (independent_bytes(dict(clean, schema_version=2, normalization=False)), UnsupportedContractVersionError, "/schema_version"),
                (independent_bytes(dict(clean, observation_lineage=bad_raw, derivation=False)), ContractShapeError, "/derivation"),
                (
                    independent_bytes(dict(clean, observation_lineage=[{"kind": "inline", "observation": dict(raw, schema_version=2, status=False)}])),
                    ContractShapeError,
                    "/observation_lineage/0/observation/schema_version",
                ),
                (independent_bytes(dict(clean, freshness_age_ns=None)), CanonicalJSONError, "/freshness_age_ns"),
                (
                    independent_bytes(dict(clean, applied_transforms=transforms)).replace(b'"direct"', '"diréct"'.encode()),
                    ContractShapeError,
                    "/derivation/kind",
                ),
                (independent_bytes(dict(clean, validity="not_applicable")), ContractHashError, "/content_hash"),
                (
                    signed(dict(clean, observation_lineage=[{"kind": "inline", "observation": semantic_raw}])),
                    ContractValidationError,
                    "/observation_lineage/0/observation/value_evidence/kind",
                ),
            )
            for data, error_type, path in cases:
                with self.subTest(path=path), self.assertRaises(error_type) as raised:
                    loads_measurement_sample_v1(data, source="staged")
                error = raised.exception
                self.assertEqual((path, "staged", FAMILY), (error.path, error.source, error.contract_family))
                if error_type is not ContractParseError:
                    self.assertEqual(uid(8), error.identity)

            with self.assertRaises(ContractParseError) as raised:
                loads_measurement_sample_v1('{\n"sample_id": ]}', source="syntax")
            self.assertEqual(
                (2, 14, "syntax", FAMILY),
                (
                    raised.exception.line,
                    raised.exception.column,
                    raised.exception.source,
                    raised.exception.contract_family,
                ),
            )

            later_raw = deepcopy(clean["observation_lineage"])
            later_raw[0]["observation"]["resource_id"] = "test/e\u0301"
            data = json.dumps(dict(clean, applied_transforms=transforms, observation_lineage=later_raw), ensure_ascii=False)
            with self.assertRaises(CanonicalJSONError) as raised:
                loads_measurement_sample_v1(data)
            self.assertEqual("/applied_transforms/0/algorithm/parameters" + "/test.level" * 32, raised.exception.path)

        admissible = deep["test.level"]
        transforms[0]["algorithm"]["parameters"] = admissible
        loads_measurement_sample_v1(signed(dict(clean, applied_transforms=transforms)))
        wrong_numeric = deepcopy(clean)
        wrong_numeric["normalization"]["value"]["value"] = 1
        with self.assertRaises(ContractShapeError) as raised:
            loads_measurement_sample_v1(signed(wrong_numeric))
        self.assertEqual("/normalization/value/value", raised.exception.path)

    def test_semantic_conflicts_follow_nested_field_order(self) -> None:
        clean = sample_wire()
        raw = clean["observation_lineage"][0]["observation"]
        conflicting = signed_dict(dict(raw, resource_id=""))
        parent = {"input_id": "test.parent", "sample_ref": reference(FAMILY, 15)}
        wrong_ref = dict(reference(FAMILY, 16), record_id="invalid")
        cases = (
            (
                dict(clean, observation_lineage=[*clean["observation_lineage"], {"kind": "inline", "observation": conflicting}]),
                "/observation_lineage/1/observation/observation_id",
            ),
            (
                dict(clean, derivation={"kind": "algorithm", "algorithm": ALGORITHM, "inputs": [parent, dict(parent, sample_ref=wrong_ref)]}),
                "/derivation/inputs/1/input_id",
            ),
            (dict(clean, quality=["conversion_failed", "conversion_failed"]), "/quality/0"),
            (
                dict(
                    clean,
                    normalization={"kind": "absent", "reason": "normalization_failed", "failed_step_id": "test.step"},
                    validity="unknown",
                    quality=["conversion_failed"],
                    applied_transforms=[{"step_id": "test.step", "algorithm": dict(ALGORITHM, definition_id="invalid")}],
                ),
                "/applied_transforms/0/step_id",
            ),
        )
        for document, path in cases:
            with self.subTest(path=path), self.assertRaises(ContractValidationError) as raised:
                loads_measurement_sample_v1(signed(document))
            self.assertEqual(path, raised.exception.path)

    def test_null_normalization_discriminants_preserve_known_shape(self) -> None:
        document = sample_wire()
        for normalization, path in (
            ({"kind": None, "reason": {}}, "/normalization/reason"),
            ({"kind": None, "reason": 3}, "/normalization/reason"),
            ({"kind": None, "reason": "test.unknown"}, "/normalization/reason"),
            ({"kind": "absent", "reason": None, "value": {"representation": "boolean", "value": False}}, "/normalization/value"),
            ({"kind": "absent", "reason": None, "payload": PAYLOAD}, "/normalization/payload"),
            ({"kind": "absent", "reason": None, "unit": {"kind": "unitless"}}, "/normalization/unit"),
        ):
            with self.subTest(path=path, normalization=normalization):
                with self.assertRaises((FDAUContractError, KeyError)) as raised:
                    loads_measurement_sample_v1(signed(dict(document, normalization=normalization)), source="nullable")
                self.assertIs(ContractShapeError, type(raised.exception))
                error = cast(ContractShapeError, raised.exception)
                self.assertEqual((path, "nullable", FAMILY, uid(8)), (error.path, error.source, error.contract_family, error.identity))
        with self.assertRaises(CanonicalJSONError) as raised:
            loads_measurement_sample_v1(signed(dict(document, normalization={"kind": "absent", "reason": None})))
        self.assertEqual("/normalization/reason", raised.exception.path)

    def test_null_inline_representation_preserves_known_element_shape(self) -> None:
        original = sample_wire()
        raw = original["observation_lineage"][0]["observation"]
        for invalid in ({}, 2, "vector"):
            value = {"representation": None, "element_representation": invalid, "value": False}
            normalization = dict(original["normalization"], value=value)
            raw_with_invalid_value = signed_dict(dict(raw, value_evidence={"kind": "inline", "value": value}))
            lineage = [{"kind": "inline", "observation": raw_with_invalid_value}]
            for document, path in (
                (dict(original, normalization=normalization), "/normalization/value/element_representation"),
                (dict(original, observation_lineage=lineage), "/observation_lineage/0/observation/value_evidence/value/element_representation"),
            ):
                with self.subTest(path=path, element=invalid):
                    with self.assertRaises((FDAUContractError, KeyError)) as raised:
                        loads_measurement_sample_v1(signed(document), source="nullable")
                    self.assertIs(ContractShapeError, type(raised.exception))
                    error = cast(ContractShapeError, raised.exception)
                    self.assertEqual((path, "nullable", FAMILY, uid(8)), (error.path, error.source, error.contract_family, error.identity))

    def test_binary_stream_ownership_and_progress(self) -> None:
        data = signed(sample_wire())
        reader = io.BytesIO(data)
        value = load_measurement_sample_v1(reader)
        output = io.BytesIO()
        dump_measurement_sample_v1(value, output)
        self.assertEqual(data, output.getvalue())
        self.assertFalse(reader.closed)
        self.assertFalse(output.closed)

        class Reader:
            calls = 0

            def read(self) -> bytes:
                self.calls += 1
                return data

        class ShortWriter:
            def __init__(self) -> None:
                self.output = bytearray()

            def write(self, chunk: memoryview) -> int:
                self.output.extend(chunk[:57])
                return min(57, len(chunk))

        nonseekable = Reader()
        self.assertEqual(value, load_measurement_sample_v1(cast(Any, nonseekable)))
        self.assertEqual(1, nonseekable.calls)
        short = ShortWriter()
        dump_measurement_sample_v1(value, cast(Any, short))
        self.assertEqual(data, bytes(short.output))

        for count, error_type in ((0, BlockingIOError), (None, BlockingIOError), (-1, OSError), (True, OSError), (len(data) + 1, OSError)):
            with self.subTest(count=count), self.assertRaises(error_type):
                dump_measurement_sample_v1(value, cast(Any, type("Writer", (), {"write": lambda _self, _data, result=count: result})()))
        for source in (io.StringIO(data.decode()), "path.json"):
            with self.assertRaises(TypeError):
                load_measurement_sample_v1(cast(Any, source))
        with self.assertRaises(TypeError):
            dump_measurement_sample_v1(value, cast(Any, "path.json"))
        with self.assertRaises(ContractShapeError):
            dumps_measurement_sample_v1(cast(Any, {}))
        with patch.object(output, "write", side_effect=OSError("I/O failure")), self.assertRaisesRegex(OSError, "I/O failure"):
            dump_measurement_sample_v1(value, output)
