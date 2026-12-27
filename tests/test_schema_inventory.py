"""Cross-family checks for the published version-1 schema inventory."""

from __future__ import annotations

import json
import shutil
import tempfile
import unittest
from pathlib import Path

from tools import installed_smoke

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src/xplane_fdau/schemas"
DOCS = ROOT / "docs/schemas"
BASE = "https://tvproductions.github.io/xplane-fdau/"
FAMILIES = (
    "measurement-catalog",
    "source-binding-catalog",
    "raw-observation",
    "measurement-sample",
    "measurement-frame",
)
NAMES = tuple(f"{stem}-v1.schema.json" for stem in FAMILIES)


def _entries() -> list[tuple[str, bytes]]:
    return [(path.name, path.read_bytes()) for path in sorted(PACKAGE.glob("*.json"))]


class SchemaInventoryTests(unittest.TestCase):
    def test_exact_family_inventory(self) -> None:
        entries = _entries()
        self.assertCountEqual(NAMES, [name for name, _ in entries])
        for stem, name in zip(FAMILIES, NAMES, strict=True):
            schema = json.loads((PACKAGE / name).read_bytes())
            self.assertEqual(BASE + "schemas/" + name, schema["$id"])
            self.assertEqual(BASE + "contracts/" + stem, schema["properties"]["contract_family"]["const"])
        installed_smoke._check_schema_inventory(reversed(entries))

    def assert_rejected(self, entries: list[tuple[str, bytes]], name: str, field: str = "") -> None:
        with self.assertRaises(installed_smoke.SmokeError) as caught:
            installed_smoke._check_schema_inventory(entries)
        self.assertIn(name, str(caught.exception))
        self.assertIn(field, str(caught.exception))

    def test_rejects_inventory_drift(self) -> None:
        entries = _entries()
        for index, (name, data) in enumerate(entries):
            with self.subTest(missing=name):
                self.assert_rejected(entries[:index] + entries[index + 1 :], name)
            with self.subTest(duplicate=name):
                self.assert_rejected([*entries, (name, data)], name, "duplicate")
        (first, payload), (second, other), *rest = entries
        extra = "unknown-v1.schema.json"
        self.assert_rejected([*entries, (extra, payload)], extra)
        self.assert_rejected([(first, other), (second, payload), *rest], first, "$id")
        self.assert_rejected([(first, b"{"), *entries[1:]], first, "JSON")
        for field, wrong in (("$id", "wrong"), ("$schema", "wrong"), ("properties", None)):
            with self.subTest(field=field):
                changed = json.loads(payload)
                changed[field] = wrong
                self.assert_rejected([(first, json.dumps(changed).encode()), *entries[1:]], first, field)
        for field, value in (
            ("contract_family", json.loads(other)["properties"]["contract_family"]["const"]),
            ("contract_family", BASE + "contracts/unknown"),
            ("schema_version", True),
            ("schema_version", 1.0),
            ("schema_version", "1"),
            ("schema_version", 2),
        ):
            with self.subTest(field=field, value=value):
                changed = json.loads(payload)
                changed["properties"][field]["const"] = value
                self.assert_rejected([(first, json.dumps(changed).encode()), *entries[1:]], first, field)

    def test_required_family_and_version(self) -> None:
        entries = _entries()
        for name, payload in entries:
            others = [entry for entry in entries if entry[0] != name]
            for field in ("contract_family", "schema_version"):
                with self.subTest(resource=name, optional=field):
                    schema = json.loads(payload)
                    schema["required"].remove(field)
                    self.assert_rejected([(name, json.dumps(schema).encode()), *others], name, field)
            for required in (None, "contract_family", ["contract_family", "schema_version", 0]):
                with self.subTest(resource=name, required=required):
                    schema = json.loads(payload)
                    if required is None:
                        del schema["required"]
                    else:
                        schema["required"] = required
                    self.assert_rejected([(name, json.dumps(schema).encode()), *others], name, "required")
            for field, wrong in (("contract_family", "integer"), ("schema_version", "number"), ("schema_version", "string")):
                with self.subTest(resource=name, field=field, wrong=wrong):
                    schema = json.loads(payload)
                    schema["properties"][field]["type"] = wrong
                    self.assert_rejected([(name, json.dumps(schema).encode()), *others], name, field)

    def assert_schema_mirrors(self, package: Path, docs: Path) -> None:
        for root, expected in ((package, set(NAMES)), (docs, {*NAMES, "fdr-record-config-v1.schema.json"})):
            paths = {path.relative_to(root).as_posix() for path in root.rglob("*.json") if path.is_file()}
            self.assertSetEqual(expected, paths, str(root))
        for name in NAMES:
            self.assertEqual((package / name).read_bytes(), (docs / name).read_bytes(), name)

    def test_schema_mirrors(self) -> None:
        self.assert_schema_mirrors(PACKAGE, DOCS)
        first, second = NAMES[:2]
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            package = shutil.copytree(PACKAGE, root / "package")
            docs = shutil.copytree(DOCS, root / "docs")
            original = (docs / first).read_bytes()
            for name, change in (("newline", original + b"\n"), ("swapped", (docs / second).read_bytes()), ("removed", None)):
                with self.subTest(case=name):
                    if change is None:
                        (docs / first).unlink()
                    else:
                        (docs / first).write_bytes(change)
                    with self.assertRaisesRegex(AssertionError, first):
                        self.assert_schema_mirrors(package, docs)
                    (docs / first).write_bytes(original)
            extra = "other-v1.schema.json"
            for directory in (docs, package):
                (directory / extra).write_bytes(original)
                with self.subTest(added=directory.name), self.assertRaisesRegex(AssertionError, extra):
                    self.assert_schema_mirrors(package, docs)
