"""The three published trees have a closed inventory and exact byte answers."""

from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from tools import release
from xplane_fdau.conformance._manifest import Success, read_manifest

from .test_conformance_context import COMPANION
from .test_conformance_corpus import MANIFEST, ROOT


def tree(path: Path) -> dict[str, bytes]:
    return {child.relative_to(path).as_posix(): child.read_bytes() for child in path.rglob("*") if child.is_file()}


class ResourceTests(unittest.TestCase):
    def test_three_exact_trees(self) -> None:
        names = {"manifest.json"}
        for item in read_manifest(MANIFEST):
            names.add(item.input_resource)
            if isinstance(item, Success):
                names.add(item.canonical_resource)
        source = tree(MANIFEST.parent)
        self.assertEqual(names, source.keys())
        for mirror in ("tests/fixtures/contracts/v1", "docs/contracts/conformance/v1"):
            self.assertEqual(source, tree(ROOT / mirror))
        self.assertEqual((ROOT / "docs/contracts/conformance/v1").parent / "v1-context.json", COMPANION)
        self.assertTrue(COMPANION.is_file())
        self.assertNotIn(COMPANION.name, names)
        self.assertEqual(2 * len(names), len(release._corpus_mirrors()))

    def test_mirror_mutations(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            for path in ("src/xplane_fdau/conformance/v1", "tests/fixtures/contracts/v1", "docs/contracts/conformance/v1"):
                shutil.copytree(MANIFEST.parent, root / path)
            docs = root / "docs/contracts/conformance/v1"
            target = docs / "accepted/measurement_frame.json"
            source = target.read_bytes()
            self.assertEqual(2 * len(tree(MANIFEST.parent)), len(release._corpus_mirrors(root)))
            for payload in (None, source.replace(b"\n", b"\r\n"), (docs / "accepted/measurement_sample.json").read_bytes()):
                if payload is None:
                    target.unlink()
                else:
                    target.write_bytes(payload)
                with self.assertRaises(release.ReleaseError):
                    release._corpus_mirrors(root)
            target.write_bytes(source)
            extra = [root / path / "extra.json" for path in ("tests/fixtures/contracts/v1", "docs/contracts/conformance/v1", "src/xplane_fdau/conformance/v1")]
            for file in extra:
                file.write_bytes(b"{}")
                with self.assertRaises(release.ReleaseError):
                    release._corpus_mirrors(root)
            for file in extra:
                file.unlink()
            try:
                target.unlink()
                target.symlink_to(root / "src/xplane_fdau/conformance/v1" / "accepted/measurement_frame.json")
            except OSError:
                return
            with self.assertRaises(release.ReleaseError):
                release._corpus_mirrors(root)
