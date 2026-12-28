"""Tests for the installed-wheel smoke-test command."""

from __future__ import annotations

import importlib.util
import io
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

import xplane_fdau
from tools import installed_smoke
from xplane_fdau.formats.xplane_fdr import FDRReader


class InstalledSmokeTests(unittest.TestCase):
    def test_installed_canonical_operations(self) -> None:
        """Reject a missing module or mismatched bytes, digest, or pin independently."""
        from dataclasses import replace

        from xplane_fdau import canonical

        runner = installed_smoke.smoke_canonical_operations
        package = Path(xplane_fdau.__file__).resolve().parent
        runner()
        with (
            mock.patch.object(installed_smoke, "ensure_outside_checkout"),
            mock.patch.object(installed_smoke, "smoke_canonical_operations", side_effect=installed_smoke.SmokeError("operation sentinel")) as called,
            self.assertRaisesRegex(installed_smoke.SmokeError, "operation sentinel"),
        ):
            installed_smoke.smoke(xplane_fdau.__version__, checkout=Path("checkout"))
        called.assert_called_once_with()
        with tempfile.TemporaryDirectory() as temp:
            folder = shutil.copytree(package, Path(temp) / "xplane_fdau", ignore=shutil.ignore_patterns("__pycache__"))
            (folder / "canonical.py").unlink()
            with self.assertRaisesRegex(installed_smoke.SmokeError, "canonical.py"):
                installed_smoke.smoke_schema_inventory(folder)
        original_definition = canonical.definition_ref
        original = canonical.record_ref
        with (
            mock.patch.object(canonical, "record_ref", side_effect=lambda x: replace(original(x), record_id="00000000-0000-4000-8000-000000000099")),
            self.assertRaisesRegex(installed_smoke.SmokeError, "record reference"),
        ):
            runner()
        encode = canonical.canonical_bytes
        with (
            mock.patch.object(canonical, "canonical_bytes", side_effect=lambda v: encode(v)[:-1] + b"!"),
            self.assertRaisesRegex(installed_smoke.SmokeError, "bytes"),
        ):
            runner()
        with mock.patch.object(canonical, "compute_content_hash", return_value="0" * 64), self.assertRaisesRegex(installed_smoke.SmokeError, "hash"):
            runner()
        with (
            mock.patch.object(canonical, "definition_ref", side_effect=lambda x: replace(original_definition(x), definition_hash="c" * 64)),
            self.assertRaisesRegex(installed_smoke.SmokeError, "definition reference"),
        ):
            runner()

    def test_smoke_rejects_missing_definition_terminator(self) -> None:
        from xplane_fdau import bindings, canonical, measurements

        encode = canonical.canonical_bytes

        def omit_definition_lf(value: object) -> bytes:
            data = encode(value)
            if isinstance(value, (measurements.MeasurementDefinition, bindings.SourceBindingDefinition)):
                return data.removesuffix(b"\n")
            return data

        with (
            mock.patch.object(canonical, "canonical_bytes", side_effect=omit_definition_lf),
            self.assertRaisesRegex(installed_smoke.SmokeError, "definition bytes"),
        ):
            installed_smoke.smoke_canonical_operations()

    def test_canonical_module_inventory(self) -> None:
        self.assertEqual(installed_smoke._EXPECTED_MODULES.count("xplane_fdau.canonical"), 1)

    def test_installed_schema_inventory(self) -> None:
        root = Path(xplane_fdau.__file__).parent
        installed_smoke.smoke_schema_inventory(root)
        with (
            mock.patch.object(installed_smoke, "ensure_outside_checkout"),
            mock.patch.object(installed_smoke, "smoke_schema_inventory", side_effect=installed_smoke.SmokeError("inventory sentinel")) as check,
            mock.patch.object(installed_smoke, "import_all_modules") as discover,
            self.assertRaisesRegex(installed_smoke.SmokeError, "inventory sentinel"),
        ):
            installed_smoke.smoke("0.1.0", checkout=Path("checkout"))
        check.assert_called_once_with(root)
        discover.assert_not_called()

    def test_rejects_unexpected_installed_content(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = shutil.copytree(Path(xplane_fdau.__file__).parent, Path(raw) / "xplane_fdau", ignore=shutil.ignore_patterns("__pycache__"))
            for extra in ("schemas/extra.json", "providers/nested/lookup.dat", "standards.py", "__pycache__/payload.json", "contracts/provider.pyc"):
                with self.subTest(extra=extra):
                    path = root / extra
                    path.parent.mkdir(parents=True, exist_ok=True)
                    path.write_bytes(b"this is not importable")
                    with self.assertRaises(installed_smoke.SmokeError) as caught:
                        installed_smoke.smoke_schema_inventory(root)
                    self.assertIn(extra, str(caught.exception))
                    path.unlink()
            schema = root / "schemas/measurement-catalog-v1.schema.json"
            data = schema.read_bytes()
            schema.unlink()
            with self.assertRaisesRegex(installed_smoke.SmokeError, schema.name):
                installed_smoke.smoke_schema_inventory(root)
            schema.write_bytes(data.replace(b"contracts/measurement-catalog", b"contracts/unrecognized"))
            with self.assertRaisesRegex(installed_smoke.SmokeError, "contract_family"):
                installed_smoke.smoke_schema_inventory(root)

    def test_installed_conformance(self) -> None:
        package = Path(xplane_fdau.__file__).parent
        installed_smoke.smoke_conformance(package)
        with tempfile.TemporaryDirectory() as raw:
            copy = shutil.copytree(package, Path(raw) / "xplane_fdau", ignore=shutil.ignore_patterns("__pycache__"))
            expected = copy / "conformance/v1/canonical/measurement_frame.json"
            expected.unlink()
            with self.assertRaisesRegex(installed_smoke.SmokeError, "measurement_frame.json"):
                installed_smoke.smoke_schema_inventory(copy)
            expected.write_bytes((package / "conformance/v1/canonical/measurement_frame.json").read_bytes())
            manifest = copy / "conformance/v1/manifest.json"
            manifest.write_bytes(manifest.read_bytes().replace(b'"canonical_sha256":"', b'"canonical_sha256":"0', 1))
            with self.assertRaisesRegex(installed_smoke.SmokeError, "manifest"):
                installed_smoke.smoke_schema_inventory(copy)
        with mock.patch.object(installed_smoke, "_CORPUS_SHA256", "0" * 64), self.assertRaisesRegex(installed_smoke.SmokeError, "manifest"):
            installed_smoke.smoke_schema_inventory(package)

    def test_rejects_corpus_junction_before_import(self) -> None:
        package = Path(xplane_fdau.__file__).parent
        with tempfile.TemporaryDirectory() as raw:
            copy = shutil.copytree(package, Path(raw) / "xplane_fdau", ignore=shutil.ignore_patterns("__pycache__"))
            target = copy / "conformance/v1"
            with (
                mock.patch.object(Path, "is_junction", autospec=True, side_effect=lambda path: path == target),
                self.assertRaisesRegex(installed_smoke.SmokeError, "link"),
            ):
                installed_smoke.smoke_schema_inventory(copy)
            if sys.platform == "win32":
                moved = target.rename(copy.parent / "displaced")
                self.assertTrue(moved.is_dir())
                subprocess.run(
                    ["cmd.exe", "/d", "/c", "mklink", "/J", "v1", str((package / "conformance/v1").resolve())],
                    cwd=target.parent,
                    capture_output=True,
                    check=True,
                    timeout=30,
                )
                self.assertTrue(target.is_junction())
                with self.assertRaisesRegex(installed_smoke.SmokeError, "link"):
                    installed_smoke.smoke_schema_inventory(copy)
            with self.assertRaisesRegex(installed_smoke.SmokeError, "origin|link"):
                installed_smoke.smoke_conformance(copy)

    def test_inventory_precedes_subpackage_imports(self) -> None:
        checkout = Path(__file__).resolve().parents[1]
        for subpackage in ("contracts", "formats.xplane_fdr", "schemas", "conformance"):
            with self.subTest(subpackage=subpackage), tempfile.TemporaryDirectory() as raw:
                folder = Path(raw)
                root = shutil.copytree(Path(xplane_fdau.__file__).parent, folder / "xplane_fdau", ignore=shutil.ignore_patterns("__pycache__"))
                initializer = root.joinpath(*subpackage.split("."), "__init__.py")
                with initializer.open("a", encoding="utf-8") as stream:
                    stream.write("\nfrom pathlib import Path\nPath('ran').touch()\n")
                (root / "unexpected_provider.py").write_text("raise RuntimeError('provider imported')", encoding="utf-8")
                marker = folder / "ran"
                prefix = [sys.executable, "-I", "-B", "-c"]
                setup = "import sys; sys.path.insert(0, sys.argv[1])\n"
                probe = (
                    setup
                    + """\
from pathlib import Path
sys.path.append(str(Path(sys.argv[2]) / 'tools'))
import installed_smoke
try:
    installed_smoke.smoke('0.1.0', checkout=Path(sys.argv[2]))
except installed_smoke.SmokeError as error:
    print(error)
else:
    raise AssertionError("unexpected provider accepted")
"""
                )
                result = subprocess.run([*prefix, probe, raw, str(checkout)], cwd=raw, capture_output=True, text=True, check=False, timeout=30)
                self.assertEqual(0, result.returncode, result.stderr)
                self.assertIn("unexpected_provider.py", result.stdout)
                self.assertFalse(marker.exists())
                subprocess.run([*prefix, setup + f"import xplane_fdau.{subpackage}", raw], cwd=raw, check=True, timeout=30)
                self.assertTrue(marker.exists())

    def test_measurement_frame_smoke_runs_and_is_called_by_installed_flow(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_measurement_frame"), "measurement-frame installed smoke absent")
        installed_smoke.smoke_measurement_frame()
        with (
            mock.patch.object(installed_smoke, "ensure_outside_checkout"),
            mock.patch.object(installed_smoke, "smoke_measurement_frame", side_effect=installed_smoke.SmokeError("frame smoke sentinel")),
            self.assertRaisesRegex(installed_smoke.SmokeError, "frame smoke sentinel"),
        ):
            installed_smoke.smoke("0.1.0", checkout=Path("checkout"))

    def test_measurement_frame_smoke_detects_bad_bytes_or_schema(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_measurement_frame"), "measurement-frame installed smoke absent")
        from xplane_fdau import acquisition

        with (
            mock.patch.object(acquisition, "dumps_measurement_frame_v1", return_value=b"{}"),
            self.assertRaises(installed_smoke.SmokeError),
        ):
            installed_smoke.smoke_measurement_frame()
        with mock.patch("importlib.resources.files", side_effect=FileNotFoundError("missing schema")), self.assertRaises(installed_smoke.SmokeError):
            installed_smoke.smoke_measurement_frame()
        with mock.patch("importlib.resources.files") as resources, self.assertRaises(installed_smoke.SmokeError):
            resources.return_value.joinpath.return_value.read_bytes.return_value = b'{"$id":"wrong","unevaluatedProperties":false}\n'
            installed_smoke.smoke_measurement_frame()

    def test_measurement_frame_smoke_requires_nested_hash_rejection(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_measurement_frame"), "measurement-frame installed smoke absent")
        from xplane_fdau import acquisition
        from xplane_fdau.contracts import ContractHashError

        original = acquisition.loads_measurement_frame_v1

        def suppress_hash(data: str | bytes, *, source: str = "<memory>") -> Any:
            try:
                return original(data, source=source)
            except ContractHashError as error:
                if error.path != "/observations/0/content_hash":
                    raise
                return None

        with (
            mock.patch.object(acquisition, "loads_measurement_frame_v1", side_effect=suppress_hash),
            self.assertRaisesRegex(installed_smoke.SmokeError, "accepted a stale observation hash"),
        ):
            installed_smoke.smoke_measurement_frame()

    def test_installed_frame_validation(self) -> None:
        from xplane_fdau import acquisition
        from xplane_fdau.contracts import ContractValidationError

        original = acquisition.validate_frame
        with mock.patch.object(acquisition, "validate_frame", wraps=original) as check:
            installed_smoke.smoke_sample_validation()
            self.assertEqual(2, check.call_count)
            valid, invalid = (call.args[0] for call in check.call_args_list)
            self.assertEqual((2, 1), (len(valid.samples), len(invalid.samples)))
            self.assertEqual(valid.observations, invalid.observations)
        with (
            mock.patch.object(acquisition, "validate_frame", return_value=None),
            self.assertRaisesRegex(installed_smoke.SmokeError, "accepted a stale frame pin"),
        ):
            installed_smoke.smoke_sample_validation()
        for change in ({"path": "/wrong"}, {"identity": valid.frame_id}, {"contract_family": valid.contract_family}):
            fields = dict(
                path="/samples/0/observation_lineage/0/observation_ref/content_hash",
                identity=invalid.samples[0].sample_id,
                contract_family=invalid.samples[0].contract_family,
            )
            fields.update(change)
            failure = ContractValidationError("bad pin", path=fields["path"], identity=fields["identity"], contract_family=fields["contract_family"])
            with (
                self.subTest(change=change),
                mock.patch.object(acquisition, "validate_frame", side_effect=(None, failure)),
                self.assertRaisesRegex(installed_smoke.SmokeError, "frame rejection lost its context"),
            ):
                installed_smoke.smoke_sample_validation()

    def test_sample_lineage_smoke_runs_and_is_called_by_installed_flow(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_sample_validation"), "sample lineage installed smoke absent")
        installed_smoke.smoke_sample_validation()
        with (
            mock.patch.object(installed_smoke, "ensure_outside_checkout"),
            mock.patch.object(installed_smoke, "smoke_sample_validation", side_effect=installed_smoke.SmokeError("sample lineage sentinel")),
            self.assertRaisesRegex(installed_smoke.SmokeError, "sample lineage sentinel"),
        ):
            installed_smoke.smoke("0.1.0", checkout=Path("checkout"))

    def test_sample_lineage_smoke_requires_stale_pin_and_age_rejection(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_sample_validation"), "sample lineage installed smoke absent")
        from xplane_fdau import acquisition
        from xplane_fdau.contracts import ContractValidationError

        original = acquisition.validate_sample
        for target in ("/observation_lineage/0/observation_ref/content_hash", "/freshness_age_ns"):

            def suppress(*args: Any, target: str = target, **kwargs: Any) -> None:
                try:
                    original(*args, **kwargs)
                except ContractValidationError as error:
                    if error.path != target:
                        raise

            with (
                self.subTest(path=target),
                mock.patch.object(acquisition, "validate_sample", side_effect=suppress),
                self.assertRaisesRegex(installed_smoke.SmokeError, "accepted invalid sample lineage"),
            ):
                installed_smoke.smoke_sample_validation()

    def test_measurement_sample_smoke_runs_and_is_called_by_installed_flow(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_measurement_sample"), "measurement-sample installed smoke absent")
        installed_smoke.smoke_measurement_sample()
        with (
            mock.patch.object(installed_smoke, "ensure_outside_checkout"),
            mock.patch.object(installed_smoke, "smoke_measurement_sample", side_effect=installed_smoke.SmokeError("sample smoke sentinel")),
            self.assertRaisesRegex(installed_smoke.SmokeError, "sample smoke sentinel"),
        ):
            installed_smoke.smoke("0.1.0", checkout=Path("checkout"))

    def test_measurement_sample_smoke_detects_bad_bytes_or_schema(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_measurement_sample"), "measurement-sample installed smoke absent")
        import xplane_fdau.acquisition as acquisition

        with (
            mock.patch.object(acquisition, "dumps_measurement_sample_v1", return_value=b"{}"),
            self.assertRaises(installed_smoke.SmokeError),
        ):
            installed_smoke.smoke_measurement_sample()
        with mock.patch("importlib.resources.files", side_effect=FileNotFoundError("missing schema")), self.assertRaises(installed_smoke.SmokeError):
            installed_smoke.smoke_measurement_sample()
        with mock.patch("importlib.resources.files") as resources, self.assertRaises(installed_smoke.SmokeError):
            resources.return_value.joinpath.return_value.read_bytes.return_value = b'{"$id":"wrong","unevaluatedProperties":false}\n'
            installed_smoke.smoke_measurement_sample()

    def test_measurement_sample_smoke_requires_rejection_of_rehashed_shape(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_measurement_sample"), "measurement-sample installed smoke absent")
        import xplane_fdau.acquisition as acquisition
        from xplane_fdau.contracts import ContractShapeError

        original = acquisition.loads_measurement_sample_v1

        def suppress_shape(data: str | bytes, *, source: str = "<memory>") -> Any:
            try:
                return original(data, source=source)
            except ContractShapeError as error:
                if error.path != "/normalization/value":
                    raise
                return None

        with (
            mock.patch.object(acquisition, "loads_measurement_sample_v1", side_effect=suppress_shape),
            self.assertRaisesRegex(installed_smoke.SmokeError, "accepted a value for absent normalization"),
        ):
            installed_smoke.smoke_measurement_sample()

    def test_raw_observation_smoke_runs_public_behavior(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_raw_observation"), "raw-observation installed smoke absent")
        installed_smoke.smoke_raw_observation()

    def test_raw_observation_smoke_is_called_by_installed_flow(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_raw_observation"), "raw-observation installed smoke absent")
        with (
            mock.patch.object(installed_smoke, "ensure_outside_checkout"),
            mock.patch.object(installed_smoke, "smoke_raw_observation", side_effect=installed_smoke.SmokeError("raw smoke sentinel")),
            self.assertRaisesRegex(installed_smoke.SmokeError, "raw smoke sentinel"),
        ):
            installed_smoke.smoke("0.1.0", checkout=Path("checkout"))

    def test_raw_observation_smoke_detects_corrupt_bytes_and_schema(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_raw_observation"), "raw-observation installed smoke absent")
        import xplane_fdau.acquisition as acquisition

        original = acquisition.dumps_raw_observation_v1
        for corruption in (
            lambda value: b"{}",
            lambda value: original(value).replace(value.content_hash.encode("ascii"), b"0" * 64, 1),
        ):
            with mock.patch.object(acquisition, "dumps_raw_observation_v1", side_effect=corruption), self.assertRaises(installed_smoke.SmokeError):
                installed_smoke.smoke_raw_observation()
        with mock.patch("importlib.resources.files", side_effect=FileNotFoundError("missing schema")), self.assertRaises(installed_smoke.SmokeError):
            installed_smoke.smoke_raw_observation()

    def test_raw_observation_smoke_detects_ineffective_status_and_timing_checks(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_raw_observation"), "raw-observation installed smoke absent")
        import xplane_fdau.acquisition as acquisition
        from xplane_fdau.contracts import ContractValidationError

        original = acquisition.loads_raw_observation_v1
        for expected_path in ("/value_evidence/kind", "/timing/receipt_clock/producer_instance_id"):

            def suppress(data: str | bytes, *, source: str = "<memory>", target: str = expected_path) -> Any:
                try:
                    return original(data, source=source)
                except ContractValidationError as error:
                    if error.path != target:
                        raise
                    return None

            with (
                self.subTest(path=expected_path),
                mock.patch.object(acquisition, "loads_raw_observation_v1", side_effect=suppress),
                self.assertRaises(installed_smoke.SmokeError),
            ):
                installed_smoke.smoke_raw_observation()

    def test_console_child_non_utf8_stderr_keeps_smoke_failure_context(self) -> None:
        command = [sys.executable, "-c", "import os; os.write(2, bytes([255])); raise SystemExit(7)"]
        try:
            installed_smoke._run(command)
        except UnicodeError:
            self.fail("child decoding escaped instead of reporting a SmokeError")
        except installed_smoke.SmokeError as error:
            self.assertIn("command failed", str(error))
            self.assertIn("\ufffd", str(error))
        else:
            self.fail("failing child was accepted")

    def test_source_binding_catalog_smoke_runs_public_behavior(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_source_binding_catalog"), "binding catalog installed smoke absent")
        installed_smoke.smoke_source_binding_catalog()

    def test_source_binding_catalog_smoke_detects_ineffective_validation(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_source_binding_catalog"), "binding catalog installed smoke absent")
        import xplane_fdau.bindings as bindings
        from xplane_fdau.contracts import ContractValidationError

        original = bindings.validate_binding_catalog
        for target in (
            "/definitions/0/measurement_ref/definition_hash",
            "/definitions/0/transforms/0/output_representation",
            "/definitions/0/failure_policy/stale",
        ):

            def suppress(bc: Any, mc: Any, *, expected_path: str = target) -> None:
                try:
                    original(bc, mc)
                except ContractValidationError as error:
                    if error.path != expected_path:
                        raise

            with (
                self.subTest(target=target),
                mock.patch.object(bindings, "validate_binding_catalog", side_effect=suppress),
                self.assertRaises(installed_smoke.SmokeError),
            ):
                installed_smoke.smoke_source_binding_catalog()

    def test_source_binding_catalog_smoke_detects_corrupt_bytes_hash_and_resource(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_source_binding_catalog"), "binding catalog installed smoke absent")
        import xplane_fdau.bindings as bindings

        original = bindings.dumps_source_binding_catalog_v1
        for corruption in (lambda value: b"{}", lambda value: original(value).replace(b'"content_hash":"', b'"content_hash":"0', 1)):
            with mock.patch.object(bindings, "dumps_source_binding_catalog_v1", side_effect=corruption), self.assertRaises(installed_smoke.SmokeError):
                installed_smoke.smoke_source_binding_catalog()
        with mock.patch("importlib.resources.files") as resources, self.assertRaises(installed_smoke.SmokeError):
            resources.return_value.joinpath.return_value.read_bytes.return_value = b"{}\n"
            installed_smoke.smoke_source_binding_catalog()
        from dataclasses import replace

        load = bindings.loads_source_binding_catalog_v1
        with (
            mock.patch.object(bindings, "loads_source_binding_catalog_v1", side_effect=lambda data: replace(load(data), catalog_revision=2)),
            self.assertRaises(installed_smoke.SmokeError),
        ):
            installed_smoke.smoke_source_binding_catalog()

    def test_source_binding_catalog_smoke_is_called_by_installed_flow(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_source_binding_catalog"), "binding catalog installed smoke absent")
        with (
            mock.patch.object(installed_smoke, "ensure_outside_checkout"),
            mock.patch.object(installed_smoke, "smoke_source_binding_catalog", side_effect=installed_smoke.SmokeError("catalog sentinel")),
            self.assertRaisesRegex(installed_smoke.SmokeError, "catalog sentinel"),
        ):
            installed_smoke.smoke("0.1.0", checkout=Path("checkout"))

    def test_source_binding_smoke_exercises_required_behavior(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_source_binding_definition"), "source binding smoke is absent")
        import xplane_fdau.bindings as bindings

        original = bindings.SourceBindingDefinition
        calls = []

        def record(**fields):
            value = original(**fields)
            calls.append(value)
            return value

        with mock.patch.object(bindings, "SourceBindingDefinition", side_effect=record):
            installed_smoke.smoke_source_binding_definition()
        self.assertEqual([0, 1], [len(value.transforms) for value in calls])
        self.assertEqual(2, len({value.content_hash for value in calls}))

    def test_source_binding_smoke_detects_corrupt_hash_and_reference(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_source_binding_definition"), "source binding smoke is absent")
        from dataclasses import replace

        import xplane_fdau.bindings as bindings

        original = bindings.SourceBindingDefinition

        def corrupt_hash(**fields):
            value = original(**fields)
            object.__setattr__(value, "_content_hash", "0" * 64)
            return value

        def corrupt_reference(**fields):
            value = original(**fields)
            object.__setattr__(value, "measurement_ref", replace(value.measurement_ref, definition_hash="c" * 64))
            return value

        for corruption in (corrupt_hash, corrupt_reference):
            with (
                self.subTest(corruption=corruption),
                mock.patch.object(bindings, "SourceBindingDefinition", side_effect=corruption),
                self.assertRaises(installed_smoke.SmokeError),
            ):
                installed_smoke.smoke_source_binding_definition()

    def test_source_binding_smoke_is_called_by_installed_flow(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_source_binding_definition"), "source binding smoke is absent")
        with (
            mock.patch.object(installed_smoke, "ensure_outside_checkout"),
            mock.patch.object(installed_smoke, "smoke_source_binding_definition", side_effect=installed_smoke.SmokeError("binding sentinel")),
            self.assertRaisesRegex(installed_smoke.SmokeError, "binding sentinel"),
        ):
            installed_smoke.smoke(xplane_fdau.__version__, checkout=Path.cwd())

    def test_source_binding_smoke_detects_ineffective_rejections(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_source_binding_definition"), "source binding smoke is absent")
        import xplane_fdau.bindings as bindings

        original = bindings.SourceBindingDefinition

        def accept_forward(**fields: Any):
            steps = fields["transforms"]
            if steps and steps[0].inputs[0].input_id == "test.future":
                fields = fields | {"transforms": []}
            return original(**fields)

        with (
            mock.patch.object(bindings, "SourceBindingDefinition", side_effect=accept_forward),
            self.assertRaisesRegex(installed_smoke.SmokeError, "forward edge"),
        ):
            installed_smoke.smoke_source_binding_definition()
        with mock.patch.object(bindings.FailurePolicy, "__post_init__"), self.assertRaisesRegex(installed_smoke.SmokeError, "unusable flagged"):
            installed_smoke.smoke_source_binding_definition()

    def test_measurement_definition_smoke_passes(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "_measurement_definition_smoke"), "measurement definition smoke is absent")
        installed_smoke._measurement_definition_smoke()

    def test_measurement_definition_smoke_detects_ineffective_entry_rejections(self) -> None:
        from xplane_fdau.measurements import _definition_io

        self.assertTrue(hasattr(installed_smoke, "_measurement_definition_smoke"), "measurement definition smoke is absent")
        original = _definition_io._measurement_definition_from_wire
        for tamper, message in (("numeric", "irrelevant numeric"), ("title", "stale hash")):

            def accept_tampered(raw: object, *, path: str = "", source: str = "<memory>", selected: str = tamper) -> object:
                if isinstance(raw, dict) and ("numeric" in raw if selected == "numeric" else raw.get("title") == "Tampered"):
                    return object()
                return original(raw, path=path, source=source)

            with (
                self.subTest(tamper=tamper),
                mock.patch.object(_definition_io, "_measurement_definition_from_wire", side_effect=accept_tampered),
                self.assertRaisesRegex(installed_smoke.SmokeError, message),
            ):
                installed_smoke._measurement_definition_smoke()

    def test_measurement_definition_smoke_detects_wrong_ownership_bytes_and_hash(self) -> None:
        import xplane_fdau.measurements as measurements
        from xplane_fdau.measurements import _definition_io, models

        self.assertTrue(hasattr(installed_smoke, "_measurement_definition_smoke"), "measurement definition smoke is absent")
        with mock.patch.object(measurements, "MeasurementDefinition", object()), self.assertRaises(installed_smoke.SmokeError):
            installed_smoke._measurement_definition_smoke()
        with mock.patch.object(_definition_io, "_measurement_definition_bytes", return_value=b"incorrect\n"), self.assertRaises(installed_smoke.SmokeError):
            installed_smoke._measurement_definition_smoke()
        with mock.patch.object(models, "_definition_content_hash", return_value="0" * 64), self.assertRaisesRegex(installed_smoke.SmokeError, "hash differs"):
            installed_smoke._measurement_definition_smoke()

    def test_measurement_definition_smoke_is_called_by_the_installed_flow(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "_measurement_definition_smoke"), "measurement definition smoke is absent")
        with (
            mock.patch.object(installed_smoke, "ensure_outside_checkout"),
            mock.patch.object(installed_smoke, "_command_path", return_value=Path("xplane-fdau")),
            mock.patch.object(installed_smoke, "_run"),
            mock.patch.object(installed_smoke, "_measurement_definition_smoke") as check,
        ):
            installed_smoke.smoke("0.1.0", checkout=Path("checkout"))
        check.assert_called_once_with()

    def test_measurement_definition_guide_examples_execute(self) -> None:
        from dataclasses import replace

        from xplane_fdau.contracts import ContractValidationError
        from xplane_fdau.measurements import MeasurementDefinition, NumericSpec, ValidityState

        page = Path(__file__).resolve().parents[1] / "docs/reference/measurement-definitions.md"
        self.assertTrue(page.is_file(), "measurement definition guide is absent")
        examples = re.findall(r"```python\n(.*?)```", page.read_text(encoding="utf-8"), re.DOTALL)
        self.assertTrue(examples)
        namespace: dict[str, object] = {}
        for example in examples:
            exec(compile(example, str(page), "exec"), namespace)
        value = namespace["definition"]
        self.assertIsInstance(value, MeasurementDefinition)
        if not isinstance(value, MeasurementDefinition):
            self.fail("guide did not construct a measurement definition")
        self.assertEqual((ValidityState.UNKNOWN,), value.allowed_validity)
        self.assertEqual((), value.allowed_quality)
        self.assertEqual(namespace["identity_hash"], value.content_hash)
        self.assertEqual(64, len(value.content_hash))
        self.assertNotEqual(value.content_hash, replace(value, definition_revision=2).content_hash)
        with self.assertRaises(ContractValidationError) as rejected:
            replace(value, numeric=NumericSpec(storage_precision_bits=1, resolution=1))
        self.assertEqual("/numeric", rejected.exception.path)

    def test_measurement_quality_smoke_detects_reordered_acceptance(self) -> None:
        from xplane_fdau.measurements import QualityFlag, _quality

        original = _quality._quality_flags

        def accept_reversed(value: object, *, path: str = "/quality") -> tuple[QualityFlag, ...]:
            if value == ("stale", "rounded"):
                return (QualityFlag.STALE, QualityFlag.ROUNDED)
            return original(value, path=path)

        with mock.patch.object(_quality, "_quality_flags", side_effect=accept_reversed), self.assertRaisesRegex(installed_smoke.SmokeError, "noncanonical"):
            installed_smoke._measurement_quality_smoke()

    def test_measurement_quality_smoke_detects_duplicate_acceptance(self) -> None:
        from xplane_fdau.measurements import QualityFlag, _quality

        original = _quality._quality_flags

        def accept_duplicate(value: object, *, path: str = "/quality") -> tuple[QualityFlag, ...]:
            if value == ("stale", "stale"):
                return (QualityFlag.STALE, QualityFlag.STALE)
            return original(value, path=path)

        with mock.patch.object(_quality, "_quality_flags", side_effect=accept_duplicate), self.assertRaisesRegex(installed_smoke.SmokeError, "noncanonical"):
            installed_smoke._measurement_quality_smoke()

    def test_measurement_quality_smoke_passes(self) -> None:
        installed_smoke._measurement_quality_smoke()

    def test_timing_smoke_detects_incorrect_difference(self) -> None:
        import xplane_fdau.contracts as contracts

        with mock.patch.object(contracts, "difference_clock_readings_ns", return_value=99), self.assertRaises(installed_smoke.SmokeError):
            installed_smoke._canonical_timing_smoke()

    def test_timing_smoke_detects_altered_utc_digits(self) -> None:
        import xplane_fdau.contracts as contracts

        original = contracts.canonical_bytes

        def broken(value: object) -> bytes:
            if type(value) is contracts.UtcInstant:
                return b'"2026-10-26T12:34:56.123456788Z"\n'
            return original(value)

        with mock.patch.object(contracts, "canonical_bytes", side_effect=broken), self.assertRaises(installed_smoke.SmokeError):
            installed_smoke._canonical_timing_smoke()

    def test_timing_smoke_passes_against_the_real_public_contracts(self) -> None:
        installed_smoke._canonical_timing_smoke()

    def test_console_child_runs_through_uv_in_the_installed_environment(self) -> None:
        command = [str(Path(sys.executable).parent / "xplane-fdau"), "fdr", "validate", "flight.fdr"]
        with mock.patch.object(installed_smoke.subprocess, "run", return_value=subprocess.CompletedProcess(command, 0)) as run:
            installed_smoke._run(command)
        self.assertEqual(
            ["uv", "run", "--offline", "--no-project", "--python", sys.executable, *command],
            run.call_args.args[0],
        )

    def test_value_smoke_rejects_incorrect_canonical_projection(self) -> None:
        import xplane_fdau.contracts as contracts

        original = contracts.canonical_bytes

        def broken(value: object) -> bytes:
            if type(value) is contracts.InlineValue:
                return b'{"element_representation":"real","representation":"fixed_array","value":[1.0,2.0]}\n'
            return original(value)

        with mock.patch.object(contracts, "canonical_bytes", side_effect=broken), self.assertRaises(installed_smoke.SmokeError):
            installed_smoke._canonical_values_smoke()

    def test_value_smoke_rejects_altered_payload_metadata(self) -> None:
        from xplane_fdau.contracts import values

        original = values._payload_reference_wire

        def broken(value: values.PayloadReference) -> dict[str, object]:
            return original(value) | {"byte_length": 999}

        with mock.patch("xplane_fdau.contracts.canonical_json._payload_reference_wire", side_effect=broken), self.assertRaises(installed_smoke.SmokeError):
            installed_smoke._canonical_values_smoke()

    def test_value_smoke_runs_without_payload_storage_access(self) -> None:
        with (
            mock.patch("builtins.open", side_effect=AssertionError("unexpected payload access")),
            mock.patch("pathlib.Path.open", side_effect=AssertionError("unexpected payload access")),
            mock.patch("pathlib.Path.read_bytes", side_effect=AssertionError("unexpected payload access")),
        ):
            installed_smoke._canonical_values_smoke()

    def test_all_installed_runtime_modules_are_discovered_and_imported(self) -> None:
        imported = installed_smoke.import_all_modules(xplane_fdau)

        self.assertCountEqual(installed_smoke._EXPECTED_MODULES, imported)
        for name in imported:
            self.assertIn(name, sys.modules)

    def test_checkout_path_detection_rejects_checkout_import(self) -> None:
        checkout = Path("C:/work/xplane-fdr").resolve()
        with self.assertRaisesRegex(installed_smoke.SmokeError, "checkout"):
            installed_smoke.ensure_outside_checkout(checkout / "src/xplane_fdau/__init__.py", checkout)

    def test_symlinked_venv_interpreter_keeps_scripts_directory_identity(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            scripts = root / "venv" / "bin"
            target = root / "base" / "python"
            scripts.mkdir(parents=True)
            target.parent.mkdir()
            target.write_text("target", encoding="utf-8")
            interpreter = scripts / "python"
            command = scripts / "xplane-fdau"
            command.write_text("command", encoding="utf-8")
            try:
                os.symlink(target, interpreter)
            except (NotImplementedError, OSError) as error:
                self.skipTest(f"symlink creation unavailable: {error}")
            self.assertEqual(command.absolute(), installed_smoke.validate_command_path(command, interpreter))
            with self.assertRaisesRegex(installed_smoke.SmokeError, "scripts directory"):
                installed_smoke.validate_command_path(root / "outside" / "xplane-fdau", interpreter)

    def test_minimal_fixtures_are_self_contained_and_parseable(self) -> None:
        self.assertTrue(installed_smoke.MINIMAL_V3.startswith(b"A\n3\n"))
        self.assertTrue(installed_smoke.MINIMAL_V4.startswith(b"A\n4\n"))
        self.assertEqual(1, len(FDRReader().read(io.StringIO(installed_smoke.MINIMAL_V3.decode("utf-8"))).samples))
        self.assertEqual(1, len(FDRReader().read(io.StringIO(installed_smoke.MINIMAL_V4.decode("utf-8"))).samples))

    def test_version_parser_requires_release_version(self) -> None:
        self.assertEqual("0.1.0", installed_smoke.parse_version(["0.1.0"]))
        with self.assertRaisesRegex(installed_smoke.SmokeError, "usage"):
            installed_smoke.parse_version([])

    def test_legacy_package_presence_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            legacy = Path(raw) / "xplane_fdr"
            legacy.mkdir()
            (legacy / "__init__.py").write_text("", encoding="utf-8")
            sys.path.insert(0, raw)
            importlib.invalidate_caches()
            try:
                with self.assertRaisesRegex(installed_smoke.SmokeError, "xplane_fdr"):
                    installed_smoke.ensure_legacy_package_absent()
            finally:
                sys.path.remove(raw)
                importlib.invalidate_caches()

    def test_smoke_uses_the_nested_native_fdr_cli(self) -> None:
        commands: list[list[str]] = []

        with (
            mock.patch.object(installed_smoke, "ensure_outside_checkout"),
            mock.patch.object(installed_smoke, "_command_path", return_value=Path("xplane-fdau")),
            mock.patch.object(installed_smoke, "_run", side_effect=commands.append),
        ):
            installed_smoke.smoke("0.1.0", checkout=Path("checkout"))

        self.assertEqual("fdr", commands[0][1])
        self.assertEqual("validate", commands[0][2])
        self.assertEqual("fdr", commands[-1][1])
        self.assertEqual("to-geojson", commands[-1][2])

    def test_smoke_rejects_wrong_installed_canonical_bytes(self) -> None:
        with (
            mock.patch.object(installed_smoke, "ensure_outside_checkout"),
            mock.patch.object(installed_smoke, "_command_path", return_value=Path("xplane-fdau")),
            mock.patch.object(installed_smoke, "_run"),
            mock.patch("xplane_fdau.contracts.canonical_bytes", return_value=b"incorrect\n"),
            self.assertRaises(installed_smoke.SmokeError),
        ):
            installed_smoke.smoke("0.1.0", checkout=Path("checkout"))

    def test_smoke_rejects_wrong_installed_reference_or_hash(self) -> None:
        for target, wrong in (
            ("xplane_fdau.contracts.identity._definition_ref_wire", {"definition_id": "wrong.id"}),
            ("xplane_fdau.contracts._content_hash._record_content_hash", "0" * 64),
            ("xplane_fdau.contracts._content_hash._definition_preimage", b"incorrect\n"),
        ):
            with (
                self.subTest(target=target),
                mock.patch.object(installed_smoke, "ensure_outside_checkout"),
                mock.patch.object(installed_smoke, "_command_path", return_value=Path("xplane-fdau")),
                mock.patch.object(installed_smoke, "_run"),
                mock.patch(target, return_value=wrong),
                self.assertRaises(installed_smoke.SmokeError),
            ):
                installed_smoke.smoke("0.1.0", checkout=Path("checkout"))

    def test_measurement_catalog_smoke_passes(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_measurement_catalog"), "catalog installed smoke is missing")
        installed_smoke.smoke_measurement_catalog()

    def test_catalog_smoke_detects_broken_serialization(self) -> None:
        from xplane_fdau.contracts import FDAUContractError

        self.assertTrue(hasattr(installed_smoke, "smoke_measurement_catalog"), "catalog installed smoke is missing")
        with (
            mock.patch("xplane_fdau.measurements.dumps_measurement_catalog_v1", return_value=b"{}\n"),
            self.assertRaises((FDAUContractError, installed_smoke.SmokeError)),
        ):
            installed_smoke.smoke_measurement_catalog()

    def test_catalog_smoke_detects_broken_rejection_paths(self) -> None:
        import json

        from xplane_fdau import measurements

        self.assertTrue(hasattr(installed_smoke, "smoke_measurement_catalog"), "catalog installed smoke is missing")
        original = measurements.loads_measurement_catalog_v1
        for selected in ("order", "hash", "version"):

            def accept_invalid(data, *, source="<memory>", selected=selected):
                raw = json.loads(data)
                entries = raw.get("definitions", [])
                pairs = [(d["definition_id"], d["definition_revision"]) for d in entries]
                matches = (
                    (selected == "order" and pairs != sorted(pairs))
                    or (selected == "hash" and raw.get("content_hash") == "0" * 64)
                    or (selected == "version" and raw.get("schema_version") == 2)
                )
                return object() if matches else original(data, source=source)

            with (
                self.subTest(selected=selected),
                mock.patch.object(measurements, "loads_measurement_catalog_v1", side_effect=accept_invalid),
                self.assertRaises(installed_smoke.SmokeError),
            ):
                installed_smoke.smoke_measurement_catalog()

    def test_catalog_smoke_detects_corrupt_installed_resource(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_measurement_catalog"), "catalog installed smoke is missing")
        resource = mock.Mock()
        resource.joinpath.return_value.read_bytes.return_value = b"{}\n"
        with mock.patch.object(installed_smoke.importlib.resources, "files", return_value=resource), self.assertRaises(installed_smoke.SmokeError):
            installed_smoke.smoke_measurement_catalog()

    def test_catalog_smoke_is_in_the_installed_flow(self) -> None:
        self.assertTrue(hasattr(installed_smoke, "smoke_measurement_catalog"), "catalog installed smoke is missing")
        with (
            mock.patch.object(installed_smoke, "ensure_outside_checkout"),
            mock.patch.object(installed_smoke, "smoke_measurement_catalog", side_effect=installed_smoke.SmokeError("catalog sentinel")),
            self.assertRaisesRegex(installed_smoke.SmokeError, "catalog sentinel"),
        ):
            installed_smoke.smoke("0.1.0", checkout=Path("checkout"))


if __name__ == "__main__":
    unittest.main()
