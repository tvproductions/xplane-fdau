"""Versioned frame interchange, nested validation and stream behavior."""

from __future__ import annotations

import io
import json
import unittest
from contextlib import ExitStack
from typing import Any, cast, override
from unittest.mock import patch

from xplane_fdau.acquisition import (
    MeasurementFrame,
    MeasurementSample,
    RawObservation,
    dump_measurement_frame_v1,
    dumps_measurement_frame_v1,
    load_measurement_frame_v1,
    loads_measurement_frame_v1,
)
from xplane_fdau.contracts import (
    CanonicalJSONError,
    ContractHashError,
    ContractParseError,
    ContractShapeError,
    ContractValidationError,
    UnsupportedContractVersionError,
)

from .measurement_frame_support import FAMILY, frame_wire, sign
from .raw_observation_support import independent_bytes, raw_observation_wire, uid


class ShortWriter(io.BytesIO):
    @override
    def write(self, buffer: object, /) -> int:
        return super().write(cast(memoryview, buffer)[:17])


class NonseekableReader(io.BytesIO):
    @override
    def seekable(self) -> bool:
        return False

    @override
    def seek(self, pos: int, whence: int = 0, /) -> int:
        raise io.UnsupportedOperation(f"no seeking: {pos=}, {whence=}")


class MeasurementFrameIOTests(unittest.TestCase):
    def test_nonseekable_reader_reports_the_attempted_seek(self) -> None:
        with NonseekableReader(b"abc") as reader:
            with self.assertRaisesRegex(io.UnsupportedOperation, "pos=2, whence=0"):
                reader.seek(2)
            with self.assertRaisesRegex(io.UnsupportedOperation, "pos=-1, whence=2"):
                reader.seek(-1, io.SEEK_END)
            self.assertEqual(reader.tell(), 0)

    def test_round_trip_keeps_both_orders_and_embedded_hashes(self) -> None:
        fields = frame_wire()
        canonical = independent_bytes(fields)
        with NonseekableReader(canonical) as stream:
            loaded = load_measurement_frame_v1(stream)
            self.assertFalse(stream.closed)
        self.assertEqual(loaded, loads_measurement_frame_v1(json.dumps(fields, indent=2)))
        self.assertEqual(fields["content_hash"], loaded.content_hash)
        self.assertEqual(canonical, dumps_measurement_frame_v1(loaded))
        self.assertEqual(tuple(item["content_hash"] for item in fields["samples"]), tuple(item.content_hash for item in loaded.samples))
        self.assertEqual(tuple(item["content_hash"] for item in fields["observations"]), tuple(item.content_hash for item in loaded.observations))
        self.assertEqual((uid(11), uid(10)), tuple(item.observation_id for item in loaded.observations))
        self.assertEqual((uid(13), uid(12)), tuple(item.sample_id for item in loaded.samples))
        reversed_raw = sign(dict(fields, observations=list(reversed(fields["observations"]))))
        reversed_frame = loads_measurement_frame_v1(independent_bytes(reversed_raw))
        self.assertNotEqual(loaded.content_hash, reversed_frame.content_hash)
        self.assertEqual((uid(10), uid(11)), tuple(item.observation_id for item in reversed_frame.observations))

    def test_empty_frame_round_trips_its_acquisition_instant(self) -> None:
        fields = dict(frame_wire(), samples=[], observations=[], limitations=[])
        del fields["acquisition_utc"], fields["acquisition_anchor"]
        canonical = independent_bytes(sign(fields))
        loaded = loads_measurement_frame_v1(canonical)
        self.assertEqual(((), (), ()), (loaded.samples, loaded.observations, loaded.limitations))
        self.assertEqual(
            (uid(9), uid(2), uid(6), 12_000_000),
            (loaded.frame_id, loaded.producer.producer_instance_id, loaded.acquisition_clock.clock_domain_id, loaded.acquisition_reading.value),
        )
        self.assertEqual(canonical, dumps_measurement_frame_v1(loaded))

    def test_rehashed_frame_still_checks_member_hashes(self) -> None:
        for which in ("samples", "sample-second", "observations", "both", "outer"):
            fields = frame_wire()
            if which in ("samples", "both"):
                fields["samples"][0]["sequence"] = 18
            if which in ("samples", "sample-second"):
                fields["samples"][1]["sequence"] = 19
            if which in ("observations", "both"):
                fields["observations"][0]["sequence"] = 9
            if which == "outer":
                fields["content_hash"] = "0" * 64
            else:
                sign(fields)
            pointer = {"outer": "/content_hash", "observations": "/observations/0/content_hash", "sample-second": "/samples/1/content_hash"}.get(
                which, "/samples/0/content_hash"
            )
            with self.subTest(which=which), self.assertRaises(ContractHashError) as raised:
                loads_measurement_frame_v1(independent_bytes(fields), source="test-frame")
            self.assertEqual(
                (pointer, "test-frame", FAMILY, uid(9)),
                (raised.exception.path, raised.exception.source, raised.exception.contract_family, raised.exception.identity),
            )

    def test_rehashed_frames_reject_descending_samples_inline_evidence_and_missing_ids(self) -> None:
        descending = frame_wire()
        descending["samples"].reverse()
        inline = frame_wire()
        inline["samples"][0]["observation_lineage"] = [{"kind": "inline", "observation": raw_observation_wire()}]
        sign(inline["samples"][0])
        missing = frame_wire()
        del missing["observations"][0]
        for fields, error, pointer in (
            (descending, ContractValidationError, "/samples/1"),
            (inline, ContractValidationError, "/samples/0/observation_lineage/0/kind"),
            (missing, ContractValidationError, "/samples/0/observation_lineage/0/observation_ref/record_id"),
        ):
            with self.subTest(pointer=pointer), self.assertRaises(error) as raised:
                loads_measurement_frame_v1(independent_bytes(sign(fields)), source="frame-member")
            self.assertEqual(
                (pointer, "frame-member", FAMILY, uid(9)),
                (raised.exception.path, raised.exception.source, raised.exception.contract_family, raised.exception.identity),
            )

    def test_rejection_honors_whole_document_validation_order(self) -> None:
        overflow = frame_wire()
        overflow["acquisition_clock"]["resolution"] = 2**63
        duplicates = independent_bytes(overflow).replace(b'"sequence":2,', b'"sequence":2,"sequence":2,', 1)
        shape = frame_wire()
        shape["acquisition_clock"]["resolution"] = 2**63
        del shape["observations"][1]["status"]
        version = dict(shape, schema_version=2)
        stale = frame_wire()
        stale["acquisition_anchor"]["utc"] = "2026-11-22T00:00:00.123456788Z"
        cases = (
            (duplicates, ContractParseError, "/observations/1/sequence"),
            (independent_bytes(version), UnsupportedContractVersionError, "/schema_version"),
            (independent_bytes(shape), ContractShapeError, "/observations/1/status"),
            (independent_bytes(overflow), CanonicalJSONError, "/acquisition_clock/resolution"),
            (independent_bytes(stale), ContractHashError, "/content_hash"),
            (independent_bytes(sign(stale)), ContractValidationError, "/acquisition_anchor/utc"),
        )
        with ExitStack() as stack:
            for record in (MeasurementFrame, MeasurementSample, RawObservation):
                stack.enter_context(patch.object(record, "__post_init__", side_effect=AssertionError("constructed before validation")))
            for raw, error, pointer in cases:
                with self.subTest(pointer=pointer, error=error), self.assertRaises(error) as raised:
                    loads_measurement_frame_v1(raw, source="nested-frame")
                self.assertEqual((pointer, "nested-frame", FAMILY), (raised.exception.path, raised.exception.source, raised.exception.contract_family))
                if error is not ContractParseError:
                    self.assertEqual(uid(9), raised.exception.identity)
                self.assertIsNone(raised.exception.line)
                self.assertIsNone(raised.exception.column)

    def test_syntax_error_keeps_parser_coordinates(self) -> None:
        with self.assertRaises(ContractParseError) as raised:
            loads_measurement_frame_v1(b'{\n"samples": [}\n', source="syntax-frame")
        self.assertEqual(("syntax-frame", 2, 13), (raised.exception.source, raised.exception.line, raised.exception.column))

    def test_embedded_family_and_lexical_version_must_match_wire_shape(self) -> None:
        for name, key, value in (
            ("samples", "contract_family", FAMILY),
            ("observations", "contract_family", FAMILY),
            *((name, "schema_version", version) for name in ("samples", "observations") for version in (True, "1", 1.0, 2)),
        ):
            fields = frame_wire()
            fields[name][0][key] = value
            with self.subTest(name=name, field=key, value=value), self.assertRaises(ContractShapeError) as raised:
                loads_measurement_frame_v1(independent_bytes(fields))
            self.assertEqual(f"/{name}/0/{key}", raised.exception.path)

    def test_embedded_parameters_keep_their_relative_depth_limit(self) -> None:
        parameters: dict[str, Any] = {}
        for _ in range(31):
            parameters = {"test.child": parameters}
        fields = frame_wire()
        algorithm = {"definition_id": "test.algorithm", "definition_revision": 1, "definition_hash": "d" * 64, "parameters": parameters}
        fields["samples"][0]["applied_transforms"] = [{"step_id": "test.step", "algorithm": algorithm}]
        sign(fields["samples"][0])
        good = independent_bytes(sign(fields))
        self.assertEqual(good, dumps_measurement_frame_v1(loads_measurement_frame_v1(good)))
        algorithm["parameters"] = {"test.child": parameters}
        with self.assertRaises(CanonicalJSONError) as raised:
            loads_measurement_frame_v1(independent_bytes(fields))
        self.assertEqual("/samples/0/applied_transforms/0/algorithm/parameters" + "/test.child" * 32, raised.exception.path)

    def test_anchor_context_errors_follow_anchor_property_order(self) -> None:
        for property_name, wrong_value in (
            ("monotonic_reading", {"clock_domain_id": uid(6), "value": 12_000_001}),
            ("utc", "2026-11-22T00:00:00.123456788Z"),
        ):
            fields = frame_wire()
            fields["acquisition_anchor"][property_name] = wrong_value
            fields["acquisition_anchor"]["uncertainty_ns"] = -1
            with self.subTest(property_name=property_name):
                with self.assertRaises(ContractValidationError) as raised:
                    loads_measurement_frame_v1(independent_bytes(sign(fields)))
                self.assertEqual(f"/acquisition_anchor/{property_name}", raised.exception.path)

    def test_frame_lineage_context_errors_precede_later_sample_fields(self) -> None:
        fields = frame_wire()
        sample, parent = fields["samples"]
        sample["observation_lineage"][0]["observation_ref"]["record_id"] = uid(60)
        sample["derivation"] = {
            "kind": "algorithm",
            "algorithm": {"definition_id": "test.algo", "definition_revision": -1, "definition_hash": "d" * 64, "parameters": {}},
            "inputs": [
                {
                    "input_id": "test.parent",
                    "sample_ref": {
                        "record_id": parent["sample_id"],
                        "contract_family": parent["contract_family"],
                        "schema_version": 1,
                        "content_hash": parent["content_hash"],
                    },
                }
            ],
        }
        sign(sample)
        with self.assertRaises(ContractValidationError) as raised:
            loads_measurement_frame_v1(independent_bytes(sign(fields)))
        self.assertEqual("/samples/0/observation_lineage/0/observation_ref/record_id", raised.exception.path)

    def test_frame_streams_preserve_ownership_and_detect_no_progress(self) -> None:
        data = independent_bytes(frame_wire())
        frame = loads_measurement_frame_v1(data)
        stream = ShortWriter()
        dump_measurement_frame_v1(frame, stream)
        self.assertEqual(data, stream.getvalue())
        self.assertFalse(stream.closed)
        for result in (0, None, -1, True, len(data) + 1):
            with (
                self.subTest(result=result),
                patch.object(stream, "write", return_value=result),
                self.assertRaises(BlockingIOError if result is None or result == 0 else OSError),
            ):
                dump_measurement_frame_v1(frame, stream)
        with patch.object(stream, "write", side_effect=OSError("write failed")), self.assertRaisesRegex(OSError, "write failed"):
            dump_measurement_frame_v1(frame, stream)
        text_stream = io.StringIO(data.decode("ascii"))
        with self.assertRaises(TypeError):
            load_measurement_frame_v1(cast(Any, text_stream))
        self.assertFalse(text_stream.closed)
        reader = NonseekableReader(data)
        with patch.object(reader, "read", side_effect=OSError("read failed")), self.assertRaisesRegex(OSError, "read failed"):
            load_measurement_frame_v1(reader)
        self.assertFalse(reader.closed)
        with (
            patch.object(stream, "write", side_effect=AssertionError("unexpected write")),
            self.assertRaises(ContractShapeError),
        ):
            dump_measurement_frame_v1(cast(Any, frame.samples[0]), stream)
