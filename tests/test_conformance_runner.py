"""Wire protocol tests for the module invocation and individual outcomes."""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import override

import xplane_fdau
from xplane_fdau.conformance._runner import run_manifest

from .binding_catalog_support import GOLDEN_CATALOG as BINDINGS
from .measurement_catalog_support import GOLDEN_CATALOG as MEASUREMENTS
from .measurement_frame_support import frame_wire
from .raw_observation_support import independent_bytes, raw_observation_wire
from .test_conformance_manifest import case, corpus, document
from .test_measurement_sample_io import signed
from .test_measurement_sample_schema import sample_wire


def result(*items: dict[str, str]) -> bytes:
    return document({"implementation_id": "xplane_fdau.python", "implementation_version": xplane_fdau.__version__, "protocol_version": 1, "results": items})


class RunnerTests(unittest.TestCase):
    @override
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        self.entry = case()
        self.pin = hashlib.sha256(MEASUREMENTS).hexdigest()
        self.entry["canonical_sha256"] = self.pin
        self.path = corpus(self.folder, [self.entry])
        self.golden = self.folder / self.entry["input_resource"]
        self.golden.write_bytes(MEASUREMENTS)
        self.passed = {"case_id": "test.alpha", "result": "passed"}
        self.failed = {"case_id": "test.alpha", "result": "failed"}

    def invoke(self, *arguments: str) -> tuple[int, bytes]:
        proc = subprocess.run([sys.executable, "-m", "xplane_fdau.conformance", *arguments], capture_output=True, check=False, timeout=30)
        self.assertNotIn(b"Traceback", proc.stderr)
        return proc.returncode, proc.stdout

    def test_five_codecs(self) -> None:
        blobs = (MEASUREMENTS, BINDINGS, independent_bytes(raw_observation_wire()), signed(sample_wire()), independent_bytes(frame_wire()))
        entries = [case(f"test.id{i}", index=i) for i in range(len(blobs))]
        for entry, blob in zip(entries, blobs, strict=True):
            entry["canonical_sha256"] = hashlib.sha256(blob).hexdigest()
        corpus(self.folder, entries)
        for entry, blob in zip(entries, blobs, strict=True):
            (self.folder / entry["input_resource"]).write_bytes(blob)
        expected = result(*(dict(self.passed, case_id=e["case_id"]) for e in entries))
        self.assertEqual((0, expected), run_manifest(self.path))
        self.assertEqual((0, expected), self.invoke(str(self.path)))

    def test_failure_variants(self) -> None:
        wrong_hash = result(dict(self.failed, actual_sha256=self.pin))
        for change in ({"canonical_sha256": "0" * 64}, {}):
            corpus(self.folder, [dict(self.entry, **change)])
            self.golden.write_bytes(MEASUREMENTS + b" " if not change else MEASUREMENTS)
            self.assertEqual((1, wrong_hash), run_manifest(self.path))
        accepted = dict(self.entry, disposition="accepted", input_resource="accepted/a.json")
        corpus(self.folder, [accepted])
        (self.folder / "accepted/a.json").write_bytes(MEASUREMENTS + b" ")
        self.golden.write_bytes(MEASUREMENTS)
        self.assertEqual((0, result(self.passed)), run_manifest(self.path))
        self.golden.write_bytes(MEASUREMENTS + b" ")
        self.assertEqual((1, wrong_hash), run_manifest(self.path))
        rejected = case(disposition="rejected")
        corpus(self.folder, [rejected])
        wire = self.folder / rejected["input_resource"]
        wire.write_bytes(MEASUREMENTS)
        self.assertEqual((1, wrong_hash), run_manifest(self.path))
        wire.write_bytes(b"\xff")
        self.assertEqual((0, result(self.passed)), run_manifest(self.path))
        for change in ({"expected_path": "/unexpected"}, {"expected_error_class": "ContractShapeError"}):
            corpus(self.folder, [dict(rejected, **change)])
            wire.write_bytes(b"\xff")
            self.assertEqual((1, result(dict(self.failed, actual_error_class="ContractParseError", actual_path=""))), run_manifest(self.path))

    def test_status_and_stdout(self) -> None:
        self.assertEqual((0, result(self.passed)), self.invoke(str(self.path)))
        for args in ((), ("missing",), (str(self.path), "extra")):
            self.assertEqual((2, b""), self.invoke(*args))
        self.path.write_bytes(b"{}")
        self.assertEqual((2, b""), self.invoke(str(self.path)))
        later = case("test.later", "rejected")
        corpus(self.folder, [self.entry, later])
        (self.folder / later["input_resource"]).unlink()
        self.assertEqual((2, b""), self.invoke(str(self.path)))

    def test_ordered_results(self) -> None:
        entries = [self.entry, case("test.second", "rejected"), case("test.third", "rejected")]
        corpus(self.folder, entries)
        self.golden.write_bytes(MEASUREMENTS)
        (self.folder / entries[1]["input_resource"]).write_bytes(MEASUREMENTS)
        (self.folder / entries[2]["input_resource"]).write_bytes(b"{")
        expected = result(self.passed, dict(self.failed, case_id="test.second", actual_sha256=self.pin), dict(self.passed, case_id="test.third"))
        self.assertEqual((1, expected), self.invoke(str(self.path)))
        self.golden.write_bytes(b"")
        code, output = run_manifest(self.path)
        self.assertEqual(1, code)
        self.assertEqual(dict(self.failed, actual_error_class="ContractParseError", actual_path=""), json.loads(output)["results"][0])
