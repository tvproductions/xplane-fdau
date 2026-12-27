"""Portable context checks over canonical v1 resources.

Run this module as a script with a published manifest and companion path.
"""

from __future__ import annotations

import json
import sys
import unittest
from hashlib import sha256
from pathlib import Path
from typing import Any

from xplane_fdau.acquisition import loads_measurement_frame_v1, validate_frame, validate_sample_closure
from xplane_fdau.bindings import loads_source_binding_catalog_v1, validate_binding_catalog
from xplane_fdau.contracts import ContractValidationError
from xplane_fdau.measurements import loads_measurement_catalog_v1

# The expected inventory is independent of both documents supplied by the caller.
EXPECTED: dict[str, tuple[str, str]] = {
    "anchored": ("frame", ""),
    "base": ("frame", ""),
    "bindings": ("bindings", ""),
    "clock_conflict": ("frame", "/observations/1/timing/receipt_clock"),
    "derived_ok": ("closure", ""),
    "duplicate_sequence": ("frame", "/samples/1/sequence"),
    "missing_definition": ("bindings", "/definitions/0/measurement_ref"),
    "missing_parent": ("closure", "/samples/0/derivation/inputs/0/sample_ref"),
    "receipt_after": ("frame", "/observations/1/timing/receipt_reading"),
    "receipt_before": ("frame", ""),
    "receipt_equal": ("frame", ""),
    "stale_and_late": ("frame", "/samples/0/observation_lineage/0/observation_ref/content_hash"),
    "stale_definition": ("bindings", "/definitions/0/measurement_ref/definition_hash"),
    "stale_observation": ("frame", "/samples/0/observation_lineage/0/observation_ref/content_hash"),
    "stale_parent": ("closure", "/samples/0/derivation/inputs/0/sample_ref/content_hash"),
    "unanchored": ("frame", "/observations/1/timing/receipt_anchor"),
}
MANIFEST = Path(__file__).resolve().parents[1] / "src/xplane_fdau/conformance/v1/manifest.json"
COMPANION = Path(__file__).resolve().parents[1] / "docs/contracts/conformance/v1-context.json"


def _check(condition: bool, label: str) -> None:
    if not condition:
        raise AssertionError(label)


def _canonical(value: object) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def _check_table(payload: bytes) -> list[dict[str, Any]]:
    table = json.loads(payload)
    _check(_canonical(table) == payload, "noncanonical context table")
    _check(set(table) == {"context_version", "checks"} and type(table["context_version"]) is int and table["context_version"] == 1, "context version")
    checks = table["checks"]
    _check(isinstance(checks, list) and len(checks) == len(EXPECTED), "context count")
    for item, (slug, (operation, pointer)) in zip(checks, sorted(EXPECTED.items()), strict=True):
        case_id = "test.context." + slug
        expected = {"result": "passed"} if not pointer else {"error_class": "ContractValidationError", "path": pointer, "result": "failed"}
        _check(
            item
            == {
                "case_id": case_id,
                "operation": operation,
                "measurement_catalog_id": "test.context.measurements",
                "binding_catalog_id": case_id if operation == "bindings" else "test.context.bindings",
                "expected": expected,
            },
            case_id,
        )
    return checks


def _inputs(manifest: Path) -> dict[str, bytes]:
    data = json.loads(manifest.read_bytes())
    inputs: dict[str, bytes] = {}
    for entry in data["cases"]:
        name = entry["case_id"]
        if not name.startswith("test.context."):
            continue
        slug = name.removeprefix("test.context.")
        _check(slug in EXPECTED or slug == "measurements", name)
        resource = f"canonical/{slug}.json"
        _check(name not in inputs and entry["disposition"] == "canonical" and entry["input_resource"] == resource == entry["canonical_resource"], name)
        wire = (manifest.parent / resource).read_bytes()
        _check(entry["canonical_sha256"] == sha256(wire).hexdigest(), name)
        inputs[name] = wire
    _check(len(inputs) == len(EXPECTED) + 1, "missing reference data")
    return inputs


def _evaluate(row: dict[str, Any], inputs: dict[str, bytes]) -> dict[str, str]:
    measurements = loads_measurement_catalog_v1(inputs[row["measurement_catalog_id"]])
    bindings = loads_source_binding_catalog_v1(inputs[row["binding_catalog_id"]])
    operation = row["operation"]
    frame = None if operation == "bindings" else loads_measurement_frame_v1(inputs[row["case_id"]])
    try:
        if frame is None:
            validate_binding_catalog(bindings, measurements)
        elif operation == "frame":
            validate_frame(frame, measurements, bindings)
        else:
            validate_sample_closure(tuple(frame.samples), tuple(frame.observations), measurements, bindings)
    except ContractValidationError as error:
        return {"result": "failed", "error_class": type(error).__name__, "path": error.path}
    return {"result": "passed"}


def check_context(manifest: Path, companion: Path) -> tuple[str, ...]:
    """Replay every published contextual operation and require exact outcomes."""
    rows = _check_table(companion.read_bytes())
    inputs = _inputs(manifest)
    matched: list[str] = []
    for row in rows:
        outcome = _evaluate(row, inputs)
        if outcome != row["expected"]:
            raise AssertionError(f"{row['case_id']}: expected {row['expected']!r}, got {outcome!r}")
        matched.append(row["case_id"])
    return tuple(matched)


class ContextTests(unittest.TestCase):
    def test_context_inventory(self) -> None:
        from copy import deepcopy

        data = json.loads(COMPANION.read_bytes())
        self.assertEqual(16, len(_check_table(_canonical(data))))
        for key, bad in (
            ("case_id", "test.unknown"),
            ("case_id", data["checks"][1]["case_id"]),
            ("measurement_catalog_id", "test.missing"),
            ("binding_catalog_id", "test.context.measurements"),
            ("operation", "closure"),
        ):
            changed = deepcopy(data)
            changed["checks"][0][key] = bad
            with self.subTest(key=key, bad=bad), self.assertRaises(AssertionError):
                _check_table(_canonical(changed))
        for key, wrong in (("path", "/wrong"), ("error_class", "ContractHashError")):
            changed = deepcopy(data)
            case = next(item for item in changed["checks"] if item["case_id"] == "test.context.receipt_after")
            case["expected"][key] = wrong
            with self.assertRaises(AssertionError):
                _check_table(_canonical(changed))
        data["checks"] = [row for row in data["checks"] if row["case_id"] != "test.context.receipt_after"]
        with self.assertRaises(AssertionError):
            _check_table(_canonical(data))

    def test_context_outcomes(self) -> None:
        self.assertEqual(tuple("test.context." + s for s in sorted(EXPECTED)), check_context(MANIFEST, COMPANION))

    def test_receipt_threshold(self) -> None:
        wires = _inputs(MANIFEST)
        controls = [json.loads(wires["test.context.receipt_" + suffix]) for suffix in ("before", "equal", "after")]
        sample = controls[0]["samples"]
        first = controls[0]["observations"][0]
        for tick, frame in enumerate(controls, 9):
            self.assertEqual(10, frame["acquisition_reading"]["value"])
            self.assertEqual(sample, frame["samples"])
            self.assertEqual(first, frame["observations"][0])
            self.assertEqual(2, len(frame["observations"]))
            self.assertEqual(tick, frame["observations"][1]["timing"]["receipt_reading"]["value"])
            self.assertEqual(first["content_hash"], sample[0]["observation_lineage"][0]["observation_ref"]["content_hash"])
        self.assertTrue(all(c["observations"][1]["observation_id"] != first["observation_id"] for c in controls))
        self.assertEqual(1, len({c["observations"][1]["observation_id"] for c in controls}))
        later = json.loads(wires["test.context.stale_and_late"])
        self.assertEqual(sample, later["samples"])
        self.assertNotEqual(first["content_hash"], later["observations"][0]["content_hash"])
        self.assertEqual(controls[-1]["observations"][1], later["observations"][1])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("provide manifest.json and v1-context.json")
    print(check_context(Path(sys.argv[1]), Path(sys.argv[2])))
