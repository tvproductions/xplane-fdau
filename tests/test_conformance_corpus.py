"""Static cross-language v1 answer checks."""

from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

from xplane_fdau.conformance._manifest import Rejection, Success, read_manifest
from xplane_fdau.conformance._runner import run_manifest
from xplane_fdau.contracts import ContractHashError

from .raw_observation_support import independent_bytes
from .test_measurement_sample_io import signed
from .test_measurement_sample_schema import sample_wire

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "src/xplane_fdau/conformance/v1/manifest.json"
PINS = {
    "real_vector": ("987c5dea09754842497dedae25dc91bae90d0b600e6be51babfa0cfda673a724", "cf0e443ff907ac6ec6a8914c784f017486accaebd5801b305d63987cc5b2620c"),
    "integer_limits": ("ee62b3250fd580a130059c7eca5b4080cc8dce9e5fb15db169c244d3a299f0de", "163c7cbd1a5460273cbb6e8e911e2fd8276ddb8ab084437543c5ff3ad7306126"),
    "measurement_sample": (
        "c3acc8325e585867795357a593551e35616fd306be4a63603315b9edb2730786",
        "d2b4f0cdcae6637b6b824babf275d9e62a330d389f3ccc99ab91d9478dfe3737",
    ),
}
EXPECTED_ERRORS = [
    "ContractParseError",
    "ContractShapeError",
    "ContractValidationError",
    "CanonicalJSONError",
    "UnsupportedContractVersionError",
    "ContractHashError",
]


def answers() -> dict[str, bytes]:
    return {item.case_id: item.input_bytes for item in read_manifest(MANIFEST)}


class CorpusTests(unittest.TestCase):
    def test_published_matrix(self) -> None:
        items = read_manifest(MANIFEST)
        expected = {
            (uri, kind)
            for uri in (
                "https://tvproductions.github.io/xplane-fdau/contracts/measurement-catalog",
                "https://tvproductions.github.io/xplane-fdau/contracts/source-binding-catalog",
                "https://tvproductions.github.io/xplane-fdau/contracts/raw-observation",
                "https://tvproductions.github.io/xplane-fdau/contracts/measurement-sample",
                "https://tvproductions.github.io/xplane-fdau/contracts/measurement-frame",
            )
            for kind in ("accepted", "canonical", "rejected")
        }
        self.assertEqual(expected, {(c.contract_family, c.disposition) for c in items})
        status, payload = run_manifest(MANIFEST)
        self.assertEqual([{"case_id": c.case_id, "result": "passed"} for c in items], json.loads(payload)["results"])
        self.assertEqual(0, status)

    def test_golden_bytes(self) -> None:
        resources = answers()
        for item in read_manifest(MANIFEST):
            if isinstance(item, Success):
                with self.subTest(case=item.case_id):
                    expected = item.canonical_bytes
                    self.assertTrue(expected.endswith(b"\n") and not expected.endswith(b"\n\n"))
                    self.assertEqual(item.canonical_sha256, hashlib.sha256(expected).hexdigest())
                    self.assertIn(expected, resources.values())
                    if item.disposition == "canonical":
                        self.assertEqual(item.input_bytes, expected)

    def test_rejection_pointers(self) -> None:
        cases = {c.case_id: c for c in read_manifest(MANIFEST)}
        matrix = [
            ["measurement_catalog", "ContractShapeError", "/bad~0~1field"],
            ["source_binding_catalog", "UnsupportedContractVersionError", "/schema_version"],
            ["raw_observation", "CanonicalJSONError", "/sequence"],
            ["measurement_sample", "ContractHashError", "/content_hash"],
            ["measurement_frame", "ContractValidationError", "/samples/1"],
        ]
        for stem, leaf, pointer in matrix:
            with self.subTest(stem=stem):
                case = cases[f"test.{stem}.rejected"]
                assert isinstance(case, Rejection)
                self.assertEqual((leaf, pointer), (case.expected_error_class, case.expected_path))

    def test_sample_hash_control(self) -> None:
        from xplane_fdau.acquisition import loads_measurement_sample_v1

        with self.assertRaises(ContractHashError) as caught:
            loads_measurement_sample_v1(independent_bytes(sample_wire()))
        self.assertEqual("/content_hash", caught.exception.path)
        self.assertEqual(signed(sample_wire()), answers()["test.measurement_sample.canonical"])

    def test_pinned_preimages(self) -> None:
        tree = answers()
        for slug, (root, file) in PINS.items():
            data = tree["test.measurement_sample.canonical" if slug == "measurement_sample" else "test.golden." + slug]
            self.assertEqual(file, hashlib.sha256(data).hexdigest())
            token = b'"content_hash":"' + root.encode() + b'",'
            self.assertIn(token, data)
            self.assertEqual(root, hashlib.sha256(data.replace(token, b"", 1)).hexdigest())
