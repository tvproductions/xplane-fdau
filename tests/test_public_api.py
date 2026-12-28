"""Contracts for the stable native FDR import surface."""

from __future__ import annotations

import ast
import subprocess
import sys
import unittest
from pathlib import Path

import xplane_fdau
import xplane_fdau.contracts as contracts
import xplane_fdau.contracts.identity as contract_identity
import xplane_fdau.contracts.provenance as contract_provenance
import xplane_fdau.formats.xplane_fdr as native_fdr
import xplane_fdau.sinks.xplane_fdr as native_sink

FORMAT_NAMES = {
    "FDRConfigError",
    "FDRDataref",
    "FDRDatarefConfig",
    "FDRError",
    "FDRHeader",
    "FDRLegacyColumn",
    "FDRMetadata",
    "FDRMetadataConfig",
    "FDRNormalizationResult",
    "FDROutputError",
    "FDRParseError",
    "FDRRecordConfig",
    "FDRReader",
    "FDRRecording",
    "FDRRecordingProfile",
    "FDRRecordingStateError",
    "FDRSample",
    "FDRSampleStream",
    "FDRStreamWriter",
    "FDRTrajectorySource",
    "FDRValidationError",
    "FDRWriter",
    "compose_profiles",
    "get_profile",
    "list_profiles",
    "load_record_config",
    "mandatory_trajectory_sources",
    "recording_to_geojson",
    "resolve_recording_definition",
}
SINK_NAMES = {
    "FDRRecordingDefinition",
    "FDRRecordingSession",
    "FDRSampleSink",
    "FDRSampleSource",
    "FDRSamplingPolicy",
    "FDRStoragePolicy",
}


class PublicAPITests(unittest.TestCase):
    def test_acquisition_exports_only_owned_models_io_and_validation(self) -> None:
        import xplane_fdau.acquisition as acquisition
        import xplane_fdau.acquisition.io as io
        import xplane_fdau.acquisition.models as models
        import xplane_fdau.acquisition.validation as validation

        expected = [
            "RawAbsentReason",
            "ObservationStatus",
            "NormalizedAbsentReason",
            "RawValueEvidence",
            "RawObservation",
            "AppliedTransform",
            "ObservationLineage",
            "Normalization",
            "DerivationInput",
            "Derivation",
            "MeasurementSample",
            "MeasurementFrame",
        ]
        expected_io = [
            "load_raw_observation_v1",
            "loads_raw_observation_v1",
            "dump_raw_observation_v1",
            "dumps_raw_observation_v1",
            "load_measurement_sample_v1",
            "loads_measurement_sample_v1",
            "dump_measurement_sample_v1",
            "dumps_measurement_sample_v1",
            "load_measurement_frame_v1",
            "loads_measurement_frame_v1",
            "dump_measurement_frame_v1",
            "dumps_measurement_frame_v1",
        ]
        self.assertEqual(expected, models.__all__)
        self.assertEqual(expected_io, io.__all__)
        expected_validation = ["validate_sample", "validate_sample_closure", "validate_frame"]
        self.assertEqual(expected_validation, validation.__all__)
        self.assertEqual(expected + expected_io + expected_validation, acquisition.__all__)
        for name in expected_validation:
            self.assertIs(getattr(validation, name), getattr(acquisition, name))
        for name in expected_io:
            self.assertIs(getattr(io, name), getattr(acquisition, name))
        for name in expected:
            self.assertIs(getattr(models, name), getattr(acquisition, name))
        self.assertEqual(["__version__"], xplane_fdau.__all__)

    def test_contracts_do_not_import_measurements(self) -> None:
        root = Path(contracts.__file__).parent
        for path in root.rglob("*.py"):
            relative = path.relative_to(root).with_suffix("")
            module = ("xplane_fdau", "contracts", *relative.parts)
            package = module[:-1]
            for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
                names: list[str] = []
                line = 0
                if isinstance(node, ast.Import):
                    names = [alias.name for alias in node.names]
                    line = node.lineno
                elif isinstance(node, ast.ImportFrom):
                    line = node.lineno
                    prefix = package[: len(package) - node.level + 1] if node.level else ()
                    target = (*prefix, *(node.module.split(".") if node.module is not None else ()))
                    names = [".".join(target), *[".".join((*target, alias.name)) for alias in node.names]]
                for name in names:
                    self.assertFalse(name == "xplane_fdau.measurements" or name.startswith("xplane_fdau.measurements."), f"{path}:{line}: {name}")

    def test_measurement_quality_exports_have_exact_ownership(self) -> None:
        import xplane_fdau.measurements as measurements
        from xplane_fdau.measurements import models

        names = [
            "ValidityState",
            "QualityFlag",
            "EnumerationMemberKind",
            "InterpolationPolicy",
            "DiscontinuityPolicy",
            "Sensitivity",
            "AxisSpec",
            "CoordinateSpec",
            "NumericSpec",
            "EnumerationMember",
            "EnumerationSpec",
            "FreshnessSpec",
            "ApplicabilitySelector",
            "MeasurementDefinition",
            "MeasurementCatalog",
        ]
        self.assertEqual(names, models.__all__)
        io_names = ["load_measurement_catalog_v1", "loads_measurement_catalog_v1", "dump_measurement_catalog_v1", "dumps_measurement_catalog_v1"]
        self.assertEqual([*names, *io_names], measurements.__all__)
        from xplane_fdau.measurements import io

        self.assertEqual(io_names, io.__all__)
        for name in io_names:
            self.assertIs(getattr(io, name), getattr(measurements, name))
        for name in names:
            self.assertIs(getattr(models, name), getattr(measurements, name))
            self.assertEqual("xplane_fdau.measurements.models", getattr(models, name).__module__)
            self.assertNotIn(name, contracts.__all__)
            self.assertFalse(hasattr(contracts, name))
            self.assertFalse(hasattr(xplane_fdau, name))
        self.assertEqual(["__version__"], xplane_fdau.__all__)

    def test_timing_exports_have_exact_ownership_and_package_identity(self) -> None:
        from xplane_fdau.contracts import timing

        names = [
            "ClockKind",
            "ClockUnit",
            "ReplayState",
            "ClockDomain",
            "ClockReading",
            "ClockAnchor",
            "UtcInstant",
            "ObservationTiming",
            "SourceTiming",
            "compare_clock_readings",
            "difference_clock_readings_ns",
        ]
        self.assertEqual(names, timing.__all__)
        for name in names:
            self.assertIs(getattr(timing, name), getattr(contracts, name))
        self.assertEqual(["__version__"], xplane_fdau.__all__)
        self.assertFalse(hasattr(timing, "AcquisitionPhase"))
        for name in ("_observation_timing_from_wire", "_validate_observation_producer"):
            self.assertNotIn(name, contracts.__all__)

    """Keep documented imports deliberate and importable."""

    def test_native_format_and_sink_export_exact_ownership_sets(self) -> None:
        """A misplaced public name must fail before it reaches the documentation."""
        self.assertEqual(["__version__"], xplane_fdau.__all__)
        self.assertEqual(FORMAT_NAMES, set(native_fdr.__all__))
        self.assertEqual(SINK_NAMES, set(native_sink.__all__))
        for name in FORMAT_NAMES:
            self.assertIsNotNone(getattr(native_fdr, name))
        for name in SINK_NAMES:
            self.assertIsNotNone(getattr(native_sink, name))

    def test_c1_2_reference_exports(self) -> None:
        self.assertCountEqual(["DefinitionRef", "RecordRef", "AlgorithmRef"], contract_identity.__all__)
        for name in contract_identity.__all__:
            self.assertIs(getattr(contracts, name), getattr(contract_identity, name))
        self.assertEqual(["__version__"], xplane_fdau.__all__)

    def test_c1_2_provenance_exports(self) -> None:
        self.assertCountEqual(
            ["Authority", "ProvenanceSource", "ProducerIdentity", "ProviderIdentity", "AdapterIdentity"],
            contract_provenance.__all__,
        )
        for name in contract_provenance.__all__:
            self.assertIs(getattr(contracts, name), getattr(contract_provenance, name))

    def test_value_exports_are_importable_through_the_semantic_package(self) -> None:
        from xplane_fdau.contracts import values

        names = [
            "ValueRepresentation",
            "ScalarRepresentation",
            "RetentionStatus",
            "InlineValue",
            "PayloadReference",
            "PayloadSpec",
            "RepresentationSpec",
            "ShapeSpec",
            "UnitSpec",
        ]
        self.assertCountEqual(names, values.__all__)
        for name in names:
            self.assertIs(getattr(values, name), getattr(contracts, name))

    def test_canonical_exports(self) -> None:
        """Verify each owning module against the reviewed export rows."""
        import importlib
        import inspect
        from typing import get_type_hints

        from xplane_fdau import acquisition, bindings, canonical, measurements

        definitions = measurements.MeasurementDefinition | bindings.SourceBindingDefinition
        records = acquisition.RawObservation | acquisition.MeasurementSample | acquisition.MeasurementFrame
        catalogs = measurements.MeasurementCatalog | bindings.SourceBindingCatalog
        signatures = {
            "canonical_bytes": (object, bytes),
            "compute_content_hash": (definitions | records | catalogs, str),
            "definition_ref": (definitions, contracts.DefinitionRef),
            "record_ref": (records, contracts.RecordRef),
        }
        self.assertEqual(["canonical_bytes", "compute_content_hash", "definition_ref", "record_ref"], canonical.__all__)
        rows = {
            "xplane_fdau.contracts.errors": [
                "FDAUContractError",
                "ContractParseError",
                "ContractShapeError",
                "ContractValidationError",
                "CanonicalJSONError",
                "UnsupportedContractVersionError",
                "ContractHashError",
            ],
            "xplane_fdau.contracts.identity": ["AlgorithmRef", "DefinitionRef", "RecordRef"],
            "xplane_fdau.contracts.provenance": ["Authority", "ProvenanceSource", "ProducerIdentity", "ProviderIdentity", "AdapterIdentity"],
            "xplane_fdau.contracts.values": [
                "ValueRepresentation",
                "ScalarRepresentation",
                "RetentionStatus",
                "InlineValue",
                "PayloadReference",
                "PayloadSpec",
                "RepresentationSpec",
                "ShapeSpec",
                "UnitSpec",
            ],
            "xplane_fdau.contracts.timing": [
                "ClockKind",
                "ClockUnit",
                "ReplayState",
                "ClockDomain",
                "ClockReading",
                "ClockAnchor",
                "UtcInstant",
                "ObservationTiming",
                "SourceTiming",
                "compare_clock_readings",
                "difference_clock_readings_ns",
            ],
            "xplane_fdau.contracts.canonical_json": ["canonical_bytes"],
            "xplane_fdau.measurements.models": [
                "ValidityState",
                "QualityFlag",
                "EnumerationMemberKind",
                "InterpolationPolicy",
                "DiscontinuityPolicy",
                "Sensitivity",
                "AxisSpec",
                "CoordinateSpec",
                "NumericSpec",
                "EnumerationMember",
                "EnumerationSpec",
                "FreshnessSpec",
                "ApplicabilitySelector",
                "MeasurementDefinition",
                "MeasurementCatalog",
            ],
            "xplane_fdau.measurements.io": [
                "load_measurement_catalog_v1",
                "loads_measurement_catalog_v1",
                "dump_measurement_catalog_v1",
                "dumps_measurement_catalog_v1",
            ],
            "xplane_fdau.bindings.models": [
                "CompanionRole",
                "FailureCondition",
                "FailureDisposition",
                "AcquisitionPhase",
                "BindingReplayPolicy",
                "BindingInputRef",
                "CompanionSource",
                "TransformInput",
                "TransformStep",
                "FailurePolicy",
                "SourceSpec",
                "SourceBindingDefinition",
                "SourceBindingCatalog",
            ],
            "xplane_fdau.bindings.io": [
                "load_source_binding_catalog_v1",
                "loads_source_binding_catalog_v1",
                "dump_source_binding_catalog_v1",
                "dumps_source_binding_catalog_v1",
            ],
            "xplane_fdau.bindings.validation": ["validate_binding_catalog"],
            "xplane_fdau.acquisition.models": [
                "RawAbsentReason",
                "ObservationStatus",
                "NormalizedAbsentReason",
                "RawValueEvidence",
                "RawObservation",
                "AppliedTransform",
                "ObservationLineage",
                "Normalization",
                "DerivationInput",
                "Derivation",
                "MeasurementSample",
                "MeasurementFrame",
            ],
            "xplane_fdau.acquisition.io": [
                "load_raw_observation_v1",
                "loads_raw_observation_v1",
                "dump_raw_observation_v1",
                "dumps_raw_observation_v1",
                "load_measurement_sample_v1",
                "loads_measurement_sample_v1",
                "dump_measurement_sample_v1",
                "dumps_measurement_sample_v1",
                "load_measurement_frame_v1",
                "loads_measurement_frame_v1",
                "dump_measurement_frame_v1",
                "dumps_measurement_frame_v1",
            ],
            "xplane_fdau.acquisition.validation": ["validate_sample", "validate_sample_closure", "validate_frame"],
        }
        self.assertEqual(14, len(rows))
        for module, names in rows.items():
            owner = importlib.import_module(module)
            family = importlib.import_module(module.rpartition(".")[0])
            self.assertCountEqual(names, owner.__all__)
            for name in names:
                self.assertIs(getattr(owner, name), getattr(family, name))
        inventories = {
            "contracts": [
                "FDAUContractError",
                "ContractParseError",
                "ContractShapeError",
                "ContractValidationError",
                "CanonicalJSONError",
                "UnsupportedContractVersionError",
                "ContractHashError",
                "DefinitionRef",
                "RecordRef",
                "AlgorithmRef",
                "Authority",
                "ProvenanceSource",
                "ProducerIdentity",
                "ProviderIdentity",
                "AdapterIdentity",
                "ValueRepresentation",
                "ScalarRepresentation",
                "RetentionStatus",
                "InlineValue",
                "PayloadReference",
                "PayloadSpec",
                "RepresentationSpec",
                "ShapeSpec",
                "UnitSpec",
                "ClockKind",
                "ClockUnit",
                "ReplayState",
                "ClockDomain",
                "ClockReading",
                "ClockAnchor",
                "UtcInstant",
                "ObservationTiming",
                "SourceTiming",
                "compare_clock_readings",
                "difference_clock_readings_ns",
                "canonical_bytes",
            ],
            "measurements": [
                "ValidityState",
                "QualityFlag",
                "EnumerationMemberKind",
                "InterpolationPolicy",
                "DiscontinuityPolicy",
                "Sensitivity",
                "AxisSpec",
                "CoordinateSpec",
                "NumericSpec",
                "EnumerationMember",
                "EnumerationSpec",
                "FreshnessSpec",
                "ApplicabilitySelector",
                "MeasurementDefinition",
                "MeasurementCatalog",
                "load_measurement_catalog_v1",
                "loads_measurement_catalog_v1",
                "dump_measurement_catalog_v1",
                "dumps_measurement_catalog_v1",
            ],
            "bindings": [
                "CompanionRole",
                "FailureCondition",
                "FailureDisposition",
                "AcquisitionPhase",
                "BindingReplayPolicy",
                "BindingInputRef",
                "CompanionSource",
                "TransformInput",
                "TransformStep",
                "FailurePolicy",
                "SourceSpec",
                "SourceBindingDefinition",
                "SourceBindingCatalog",
                "load_source_binding_catalog_v1",
                "loads_source_binding_catalog_v1",
                "dump_source_binding_catalog_v1",
                "dumps_source_binding_catalog_v1",
                "validate_binding_catalog",
            ],
            "acquisition": [
                "RawAbsentReason",
                "ObservationStatus",
                "NormalizedAbsentReason",
                "RawValueEvidence",
                "RawObservation",
                "AppliedTransform",
                "ObservationLineage",
                "Normalization",
                "DerivationInput",
                "Derivation",
                "MeasurementSample",
                "MeasurementFrame",
                "load_raw_observation_v1",
                "loads_raw_observation_v1",
                "dump_raw_observation_v1",
                "dumps_raw_observation_v1",
                "load_measurement_sample_v1",
                "loads_measurement_sample_v1",
                "dump_measurement_sample_v1",
                "dumps_measurement_sample_v1",
                "load_measurement_frame_v1",
                "loads_measurement_frame_v1",
                "dump_measurement_frame_v1",
                "dumps_measurement_frame_v1",
                "validate_sample",
                "validate_sample_closure",
                "validate_frame",
            ],
        }
        for family, names in inventories.items():
            self.assertEqual(names, importlib.import_module(f"xplane_fdau.{family}").__all__)
        for name in canonical.__all__:
            fn = getattr(canonical, name)
            self.assertEqual("xplane_fdau.canonical", fn.__module__)
            params = inspect.signature(fn).parameters
            self.assertEqual(["value"], list(params))
            self.assertIs(params["value"].kind, inspect.Parameter.POSITIONAL_OR_KEYWORD)
            self.assertIs(params["value"].default, inspect.Parameter.empty)
            argument, result = signatures[name]
            self.assertEqual({"value": argument, "return": result}, get_type_hints(fn))
            self.assertFalse(hasattr(xplane_fdau, name))
        for module in (contracts, contracts.identity, contracts.canonical_json):
            for name in ("definition_ref", "record_ref", "compute_content_hash"):
                self.assertFalse(hasattr(module, name))

    def test_cold_canonical_imports(self) -> None:
        """Model imports stay independent of the cross-family operations."""
        for module in ("contracts", "measurements", "bindings", "acquisition", "canonical"):
            with self.subTest(first=module):
                check = f"""import sys
import xplane_fdau.{module}
assert ('xplane_fdau.canonical' in sys.modules) == (module_first == 'canonical')
from xplane_fdau import canonical, contracts
from xplane_fdau.measurements import loads_measurement_catalog_v1
from pathlib import Path
doc = loads_measurement_catalog_v1(Path('tests/fixtures/contracts/v1/canonical/measurement_catalog.json').read_bytes())
assert canonical.definition_ref(doc.definitions[0]).definition_hash == doc.definitions[0].content_hash
assert canonical.compute_content_hash(doc) == doc.content_hash
assert canonical.canonical_bytes(doc) == Path('tests/fixtures/contracts/v1/canonical/measurement_catalog.json').read_bytes()
assert canonical.definition_ref.__module__ == 'xplane_fdau.canonical'
assert contracts.canonical_bytes({{}}) == b'{{}}\\n'
"""
                result = subprocess.run(
                    [sys.executable, "-B", "-c", f"module_first={module!r}\n" + check],
                    cwd=Path(__file__).resolve().parents[1],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(0, result.returncode, result.stderr)

    def test_contracts_own_only_common_names_and_resources(self) -> None:
        for name in ("definition_ref", "record_ref", "compute_content_hash", "MeasurementCatalog", "RawObservation", "MeasurementFrame", "load_record"):
            with self.subTest(name=name):
                self.assertFalse(hasattr(contracts, name))
            self.assertFalse(hasattr(xplane_fdau, name))
        root = Path(__file__).parents[1] / "src/xplane_fdau/contracts"
        self.assertFalse((root / "schemas").exists())
        self.assertFalse((root / "fixtures").exists())

    def test_formats_do_not_depend_on_sinks_and_sink_imports_only_format_or_stdlib(self) -> None:
        """A format-to-sink edge would invert the native boundary."""
        project_root = Path(__file__).parents[1]
        formats_root = project_root / "src" / "xplane_fdau" / "formats"
        for path in formats_root.rglob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        self.assertFalse(alias.name == "xplane_fdau.sinks" or alias.name.startswith("xplane_fdau.sinks."))
                if isinstance(node, ast.ImportFrom):
                    resolved = self._resolve_import(path, node)
                    self.assertFalse(resolved == "xplane_fdau.sinks" or resolved.startswith("xplane_fdau.sinks."))

        sink_path = project_root / "src" / "xplane_fdau" / "sinks" / "xplane_fdr.py"
        tree = ast.parse(sink_path.read_text(encoding="utf-8"), filename=str(sink_path))
        allowed_stdlib = set(__import__("sys").stdlib_module_names) | {"__future__"}
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self.assertIn(alias.name.split(".", 1)[0], allowed_stdlib)
            if isinstance(node, ast.ImportFrom):
                self.assertEqual(0, node.level)
                module = node.module or ""
                if module.startswith("xplane_fdau"):
                    native_format = "xplane_fdau.formats.xplane_fdr"
                    self.assertTrue(module == native_format or module.startswith(f"{native_format}."))
                else:
                    self.assertIn(module.split(".", 1)[0], allowed_stdlib)

    @staticmethod
    def _resolve_import(path: Path, node: ast.ImportFrom) -> str:
        if node.level == 0:
            return node.module or ""
        project_root = Path(__file__).parents[1]
        module_parts = list(path.relative_to(project_root / "src").with_suffix("").parts)
        if module_parts[-1] != "__init__":
            module_parts.pop()
        else:
            module_parts.pop()
        parent = module_parts[: len(module_parts) - node.level + 1]
        if node.module is not None:
            parent.extend(node.module.split("."))
        return ".".join(parent)


class BindingPublicAPITests(unittest.TestCase):
    def test_binding_support_exports_have_exact_ownership(self) -> None:
        from xplane_fdau import bindings
        from xplane_fdau.bindings import models

        names = [
            "CompanionRole",
            "FailureCondition",
            "FailureDisposition",
            "AcquisitionPhase",
            "BindingReplayPolicy",
            "BindingInputRef",
            "CompanionSource",
            "TransformInput",
            "TransformStep",
            "FailurePolicy",
            "SourceSpec",
            "SourceBindingDefinition",
            "SourceBindingCatalog",
        ]
        self.assertEqual(names, models.__all__)
        self.assertEqual(
            [
                *names,
                "load_source_binding_catalog_v1",
                "loads_source_binding_catalog_v1",
                "dump_source_binding_catalog_v1",
                "dumps_source_binding_catalog_v1",
                "validate_binding_catalog",
            ],
            bindings.__all__,
        )
        self.assertFalse(hasattr(bindings, "ResourceSelection"))
        for name in names:
            self.assertIs(getattr(models, name), getattr(bindings, name))
            self.assertEqual("xplane_fdau.bindings.models", getattr(models, name).__module__)
            self.assertFalse(hasattr(xplane_fdau, name))
            self.assertFalse(hasattr(contracts, name))
