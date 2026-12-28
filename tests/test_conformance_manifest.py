"""Closed v1 corpus metadata and disposition-specific resources."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any, override

from xplane_fdau.conformance._manifest import CorpusError, Rejection, read_manifest

FAMILIES = (
    "https://tvproductions.github.io/xplane-fdau/contracts/measurement-catalog",
    "https://tvproductions.github.io/xplane-fdau/contracts/source-binding-catalog",
    "https://tvproductions.github.io/xplane-fdau/contracts/raw-observation",
    "https://tvproductions.github.io/xplane-fdau/contracts/measurement-sample",
    "https://tvproductions.github.io/xplane-fdau/contracts/measurement-frame",
)


def document(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def case(name: str = "test.alpha", disposition: str = "canonical", index: int = 0) -> dict[str, Any]:
    resource = disposition + "/" + name + ".json"
    fields = {
        "case_id": name,
        "requirement_id": "contract.example",
        "contract_family": FAMILIES[index],
        "schema_version": 1,
        "disposition": disposition,
        "input_resource": resource,
    }
    if disposition == "rejected":
        fields.update(expected_error_class="ContractParseError", expected_path="")
    else:
        fields.update(canonical_resource="canonical/" + name + ".json", canonical_sha256="a" * 64)
    return fields


def corpus(root: Path, cases: list[dict[str, Any]]) -> Path:
    manifest = root / "manifest.json"
    for entry in cases:
        for key in ("input_resource", "canonical_resource"):
            if key in entry:
                file = root / entry[key]
                file.parent.mkdir(exist_ok=True, parents=True)
                file.write_bytes(b"{}\n")
    manifest.write_bytes(document({"corpus_schema_version": 1, "cases": cases}))
    return manifest


class ManifestTests(unittest.TestCase):
    @override
    def setUp(self) -> None:
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.path = corpus(self.root, [case()])
        self.valid = self.path.read_bytes()

    def invalid(self, data: bytes) -> None:
        self.path.write_bytes(data)
        with self.assertRaises(CorpusError):
            read_manifest(self.path)

    def invalid_cases(self, *cases: dict[str, Any]) -> None:
        self.invalid(document({"corpus_schema_version": 1, "cases": cases}))

    def test_exact_manifest(self) -> None:
        self.assertEqual("test.alpha", read_manifest(self.path)[0].case_id)
        for data in (
            b"",
            b"{",
            b"\xff",
            b"\xef\xbb\xbf" + self.valid,
            self.valid.rstrip(),
            self.valid + b"\n",
            self.valid.replace(b":1", b": 1"),
            self.valid.replace(b'"cases":', b'"cases":[],"cases":'),
            b'{"cases":[],"corpus_schema_version":1}\n',
        ):
            with self.subTest(data=data[:30]):
                self.invalid(data)
        for version in (True, 1.0, 2, None):
            self.invalid(document({"cases": [case()], "corpus_schema_version": version}))
        self.invalid(document({"cases": [case()], "corpus_schema_version": 1, "content_hash": "a" * 64}))
        self.invalid(document({"cases": [case()]}))
        self.invalid_cases()
        self.invalid_cases(case(), case())
        self.invalid_cases(case("test.z"), case())
        self.invalid_cases(case(), dict(case(), case_id="test.b"))
        self.invalid_cases(case(), dict(case("test.b", "accepted"), canonical_resource=case()["input_resource"], canonical_sha256="b" * 64))

    def test_case_variants(self) -> None:
        for variant in ("accepted", "canonical", "rejected"):
            base = case(disposition=variant)
            corpus(self.root, [base])
            for key in base:
                with self.subTest(key=key, variant=variant):
                    modified = base.copy()
                    del modified[key]
                    self.invalid_cases(modified)
            for field, value in (
                ("extra", 1),
                ("case_id", "invalid.id"),
                ("case_id", "test.Bad"),
                ("case_id", "test." + "x" * 251),
                ("requirement_id", "no"),
                ("schema_version", True),
                ("schema_version", 1.0),
                ("contract_family", FAMILIES[0] + "/"),
                ("disposition", "pass"),
                ("expected_error_class", "ValueError"),
                ("expected_path", "a/b"),
                ("expected_path", "/a/~2b"),
                ("expected_path", "/a/~"),
                ("canonical_sha256", "F" * 64),
                ("canonical_sha256", "0" * 63),
            ):
                with self.subTest(variant=variant, field=field, value=value):
                    self.invalid_cases(dict(base, **{field: value}))
            self.invalid_cases(
                dict(
                    base,
                    **(
                        {"canonical_resource": "canonical/x.json", "canonical_sha256": "0" * 64}
                        if variant == "rejected"
                        else {"expected_error_class": "ContractParseError", "expected_path": ""}
                    ),
                )
            )
        for pointer in ("", "/", "//", "/a~1b~0c", "/x//"):
            ok = case(disposition="rejected")
            ok["expected_path"] = pointer
            rejection = read_manifest(corpus(self.root, [ok]))[0]
            assert isinstance(rejection, Rejection)
            self.assertEqual(pointer, rejection.expected_path)

    def test_family_matrix(self) -> None:
        entries = [case(f"test.family_{i}.{d}", d, i) for i in range(5) for d in ("accepted", "canonical", "rejected")]
        cases = read_manifest(corpus(self.root, entries))
        self.assertEqual(15, len(cases))
        self.assertEqual(set(FAMILIES), {item.contract_family for item in cases})

    def test_resource_paths(self) -> None:
        for path in (
            "",
            ".",
            "..",
            "other/file",
            "/canonical/a",
            "canonical/a:b",
            "canonical/../b",
            "canonical//x",
            "canonical/./foo",
            "canonical/a/",
            "canonical/a\\b",
            "canonical/C:/foo",
            "//host/share",
            "canonical/missing",
            "canonical/",
        ):
            with self.subTest(path=path):
                self.invalid_cases(dict(case(), input_resource=path))
                self.invalid_cases(dict(case(), canonical_resource=path))
        ok = case(disposition="rejected")
        path = corpus(self.root, [ok])
        (self.root / ok["input_resource"]).write_bytes(b"\xff")
        self.assertEqual(b"\xff", read_manifest(path)[0].input_bytes)
        try:
            (self.root / "canonical" / "linked").symlink_to(self.root.parent, target_is_directory=True)
        except OSError:
            return
        self.invalid_cases(dict(case(), input_resource=f"canonical/linked/{self.root.name}/canonical/test.alpha.json"))

    def test_distinct_input_paths_can_share_installed_bytes(self) -> None:
        first, second = case(), case("test.beta")
        # A wheel installer can hard-link identical fixtures under distinct names.
        (self.root / second["input_resource"]).hardlink_to(self.root / first["input_resource"])
        self.path.write_bytes(document({"corpus_schema_version": 1, "cases": [first, second]}))
        self.assertEqual(["test.alpha", "test.beta"], [item.case_id for item in read_manifest(self.path)])
