"""Independent inventory and numeric, text, timing, ordering and reference controls."""

from __future__ import annotations

import json
import unittest
from typing import override

from xplane_fdau.conformance._manifest import Rejection, read_manifest
from xplane_fdau.contracts import CanonicalJSONError
from xplane_fdau.contracts.canonical_json import _encode_document

from .test_conformance_corpus import EXPECTED_ERRORS, MANIFEST, answers


class BoundaryTests(unittest.TestCase):
    @override
    def setUp(self) -> None:
        self.cases = {item.case_id: item for item in read_manifest(MANIFEST)}
        self.data = answers()

    def check_cases(self, requirement: str, accepted: str, rejected: str) -> None:
        for disposition, names in (("accepted", accepted), ("rejected", rejected)):
            for slug in names.split():
                key = "test.boundary." + slug
                with self.subTest(case=key):
                    item = self.cases[key]
                    self.assertEqual((disposition, "contract." + requirement), (item.disposition, item.requirement_id))
                    if isinstance(item, Rejection):
                        self.assertTrue(item.expected_error_class in EXPECTED_ERRORS)
                    else:
                        self.assertEqual(self.data["test.golden." + slug], item.canonical_bytes)

    def test_numeric_tokens(self) -> None:
        self.check_cases("numeric", "real_vector integer_limits", "integer_high integer_low real_overflow real_underflow bool_integer nonfinite duplicate")
        self.assertEqual(set(EXPECTED_ERRORS), {c.expected_error_class for c in self.cases.values() if isinstance(c, Rejection)})

    def test_numeric_preimages(self) -> None:
        pairs = [
            [
                "real_vector",
                "[-0.0,1e0,5e-324,1.7976931348623157e308,1.0,1.0000000000000002,1e-7,1e-6,1e20,1e21]",
                "[0.0,1.0,5e-324,1.7976931348623157e+308,1.0,1.0000000000000002,1e-7,0.000001,100000000000000000000.0,1e+21]",
            ],
            ["integer_limits", "[-9223372036854775808,9223372036854775807,-0]", "[-9223372036854775808,9223372036854775807,0]"],
        ]
        for slug, tokens, canonical in pairs:
            wire = self.data["test.boundary." + slug]
            self.assertEqual(1, wire.count(tokens.encode()))
            self.assertEqual(self.data["test.golden." + slug], wire.replace(tokens.encode(), canonical.encode(), 1))

    def test_unicode_bytes(self) -> None:
        self.check_cases("unicode", "text", "decomposed surrogate bad_utf8")
        self.assertEqual(b"\xff", self.data["test.boundary.bad_utf8"])
        value = self.data["test.golden.text"]
        self.assertIn("é".encode(), value)
        self.assertIn(bytes((0xF0, 0x90, 0x80, 0x80)), value)
        self.assertEqual('{"\ue000":1,"\U00010000":2}\n'.encode(), _encode_document({"\U00010000": 2, "\ue000": 1}))
        with self.assertRaises(CanonicalJSONError):
            _encode_document({1: "bad"})

    def test_timing_and_order(self) -> None:
        self.check_cases("timing", "clock", "anchor_drift clock_owner")
        self.check_cases("ordering", "arrival", "duplicate_nested catalog_order")
        before, after = (json.loads(self.data[name]) for name in ("test.measurement_frame.canonical", "test.golden.arrival"))
        self.assertNotEqual(before["content_hash"], after["content_hash"])
        self.assertEqual(before["observations"][::-1], after["observations"])
        self.assertEqual(before["samples"], after["samples"])
        rejection = self.cases["test.boundary.duplicate_nested"]
        assert isinstance(rejection, Rejection)
        self.assertEqual("/observations/1/sequence", rejection.expected_path)

    def test_lineage(self) -> None:
        self.check_cases("lineage", "inline derived", "inline_status frame_inline")
        inputs = json.loads(self.data["test.golden.derived"])["derivation"]["inputs"]
        self.assertEqual(["test.z", "test.a"], [edge["input_id"] for edge in inputs])

    def test_catalog_pins(self) -> None:
        self.check_cases("references", "", "missing_observation nested_hash")
