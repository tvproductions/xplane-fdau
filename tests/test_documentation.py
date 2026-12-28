"""User-documentation contracts for the published toolkit."""

from __future__ import annotations

import hashlib
import unittest
from pathlib import Path
from typing import Any, cast

ROOT = Path(__file__).resolve().parents[1]


class DocumentationTests(unittest.TestCase):
    def test_canonical_walkthrough(self) -> None:
        """The published example pins real evidence without checkout-only helpers."""
        import io
        import re
        from contextlib import redirect_stdout

        for path in ["README.md", "docs/reference/canonical-api.md"]:
            with self.subTest(path=path):
                page = ROOT / path
                content = page.read_text(encoding="utf-8")
                blocks = re.findall(r"```python\n(.*?)```", content, re.DOTALL)
                self.assertEqual(len(blocks), 1)
                expected = re.findall(r"```text\n(.*?)```", content, re.DOTALL)
                self.assertEqual(len(expected), 1)
                namespace: dict[str, Any] = {}
                output = io.StringIO()
                with redirect_stdout(output):
                    exec(compile(blocks[0], str(page), "exec"), namespace)
                self.assertEqual(output.getvalue(), expected[0])
                self.assertEqual(namespace["digest"], "f54509db50da50bd1c72c59ed3b4ce736d97ff31c16cdc07e5790ccd55a745b9")
                self.assertEqual(namespace["pin"].definition_id, "test.boolean")
                self.assertEqual(namespace["record"].record_id, "00000000-0000-4000-8000-000000000001")
                self.assertEqual(namespace["record"].content_hash, "64903f6b6d62750e6fb562eacb240b1efef76336f0b4ca44f41b1f3ab5941f83")
                self.assertEqual(namespace["record"].schema_version, 1)
                self.assertEqual(namespace["encoded"], (ROOT / "tests/fixtures/contracts/v1/canonical/measurement_catalog.json").read_bytes())

    def test_canonical_reference(self) -> None:
        """The recommendation and both encoder paths are discoverable."""
        navigation = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
        for location in ("reference/canonical-contracts.md", "reference/canonical-api.md"):
            self.assertIn(location, navigation)
            self.assertIn(location, (ROOT / "docs/index.md").read_text(encoding="utf-8"))
            self.assertIn("docs/" + location, (ROOT / "README.md").read_text(encoding="utf-8"))
        reference = (ROOT / "docs/reference/canonical-api.md").read_text(encoding="utf-8")
        for label in ("definition_ref", "record_ref", "compute_content_hash", "canonical_bytes"):
            self.assertIn("canonical." + label + "(", reference)
        for page in ["docs/reference/measurement-catalogs.md", "docs/reference/source-binding-definitions.md", "docs/reference/source-binding-catalogs.md"]:
            self.assertIn("canonical-api.md", (ROOT / page).read_text(encoding="utf-8"))

    def test_measurement_sample_guide_round_trips_and_links_schema(self) -> None:
        import json
        import re

        page = ROOT / "docs/reference/measurement-samples.md"
        self.assertTrue(page.is_file(), "measurement-sample reference absent")
        text = page.read_text(encoding="utf-8")
        namespace: dict[str, Any] = {}
        examples = re.findall(r"\x60\x60\x60python\n(.*?)\x60\x60\x60", text, re.DOTALL)
        self.assertTrue(examples)
        for example in examples:
            exec(compile(example, str(page), "exec"), namespace)
        self.assertEqual(namespace["sample"], namespace["restored"])
        self.assertEqual(namespace["wire"], namespace["dumps_measurement_sample_v1"](namespace["restored"]))
        self.assertEqual(12_000_000, json.loads(namespace["wire"])["freshness_age_ns"])
        self.assertEqual("absent", namespace["unavailable"].normalization.kind)
        self.assertEqual(namespace["restored"].sample_id, namespace["validation_identity"])
        self.assertEqual("/freshness_age_ns", namespace["validation_path"])
        self.assertEqual(namespace["restored"].sample_id, namespace["derived"].derivation.inputs[0].sample_ref.record_id)
        self.assertIn("../schemas/measurement-sample-v1.schema.json", text)
        self.assertIn("reference/measurement-samples.md", (ROOT / "mkdocs.yml").read_text(encoding="utf-8"))

    def test_raw_observation_guide_round_trips_and_links_schema(self) -> None:
        import json
        import re

        page = ROOT / "docs/reference/raw-observations.md"
        self.assertTrue(page.is_file(), "raw-observation reference absent")
        text = page.read_text(encoding="utf-8")
        namespace: dict[str, Any] = {}
        examples = re.findall(r"\x60\x60\x60python\n(.*?)\x60\x60\x60", text, re.DOTALL)
        self.assertTrue(examples)
        for example in examples:
            exec(compile(example, str(page), "exec"), namespace)
        self.assertEqual(namespace["observation"], namespace["restored"])
        self.assertIs(False, namespace["restored"].value_evidence.value.value)
        self.assertEqual("absent", namespace["unavailable"].value_evidence.kind)
        self.assertNotIn("source_timing", json.loads(namespace["wire"])["timing"])
        self.assertIn("../schemas/raw-observation-v1.schema.json", text)
        self.assertIn("reference/raw-observations.md", (ROOT / "mkdocs.yml").read_text(encoding="utf-8"))

    def test_source_binding_catalog_guide_examples_execute(self) -> None:
        import re

        from xplane_fdau.bindings import validate_binding_catalog

        page = ROOT / "docs/reference/source-binding-catalogs.md"
        self.assertTrue(page.is_file(), "binding catalog guide absent")
        namespace: dict[str, Any] = {}
        examples = re.findall(r"```python\n(.*?)```", page.read_text(encoding="utf-8"), re.DOTALL)
        self.assertTrue(examples)
        for example in examples:
            exec(compile(example, str(page), "exec"), namespace)
        self.assertEqual(namespace["binding_catalog"], namespace["restored_catalog"])
        self.assertEqual(2, len(namespace["binding_catalog"].definitions))
        self.assertIsNone(validate_binding_catalog(namespace["binding_catalog"], namespace["measurement_catalog"]))
        self.assertTrue(namespace["stale_reference_rejected"])
        self.assertIn("reference/source-binding-catalogs.md", (ROOT / "mkdocs.yml").read_text(encoding="utf-8"))

    def test_source_binding_guide_example_executes_and_states_boundary(self) -> None:
        import re

        page = ROOT / "docs/reference/source-binding-definitions.md"
        self.assertTrue(page.is_file(), "source binding guide is absent")
        text = page.read_text(encoding="utf-8")
        namespace: dict[str, object] = {}
        examples = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
        self.assertTrue(examples)
        for example in examples:
            exec(compile(example, str(page), "exec"), namespace)
        self.assertEqual(1, len(cast(Any, namespace["converted"]).transforms))
        for phrase in ("declared", "observed", "C2.4", "constructor", "semantic", "accept_flagged", "synthetic"):
            self.assertIn(phrase, text)
        self.assertIn("canonical-api.md", text)
        self.assertIn("reference/source-binding-definitions.md", (ROOT / "mkdocs.yml").read_text(encoding="utf-8"))
        for target in re.findall(r"\]\(([^)#]+)(?:#[^)]*)?\)", text):
            if "://" not in target:
                self.assertTrue((page.parent / target).resolve().is_file(), target)

    def test_timing_reference_examples_execute_with_exact_precision(self) -> None:
        import re

        page = ROOT / "docs/reference/contracts-timing.md"
        namespace: dict[str, object] = {}
        examples = re.findall(r"```python\n(.*?)```", page.read_text(encoding="utf-8"), re.DOTALL)
        self.assertTrue(examples)
        for example in examples:
            exec(compile(example, str(page), "exec"), namespace)
        self.assertEqual(2000, namespace["elapsed_ns"])
        self.assertIs(True, namespace["precision_rejected"])

    """Protect the active FDAU and native-FDR documentation contract."""

    def test_superseded_core_plan_cannot_be_mistaken_for_active_work(self) -> None:
        """Agents must reach current authority before historical execution steps."""
        plan = self._read_required_text(ROOT / "docs/superpowers/plans/2026-08-08-xplane-fdr-core.md")

        notice = "**Superseded — non-executable:**"
        self.assertIn(notice, plan)
        self.assertLess(plan.index(notice), plan.index("**For agentic workers:**"))
        self.assertIn(
            "../../architecture/xplane12_virtual_fdau_ecosystem_design.md",
            plan,
        )
        self.assertIn(
            "../specs/2026-08-09-xplane-fdau-identity-fdr-kernel-migration-design.md",
            plan,
        )

    def test_migration_spec_records_historical_unreleased_completion(self) -> None:
        """The completed migration remains historical and unreleased."""
        specification = self._read_required_text(ROOT / "docs/superpowers/specs/2026-08-09-xplane-fdau-identity-fdr-kernel-migration-design.md")

        self.assertIn("- **Governance:** historical", specification)
        self.assertIn("- **Status:** completed", specification)
        self.assertIn("- **Disposition:** Completed under `M0`.", specification)
        self.assertIn(
            "> **Historical completion:** Implemented and verified under `M0`, but version\n> `0.1.0` remains unreleased.",
            specification,
        )
        self.assertNotIn("**Status:** Draft", specification)

    def test_mkdocs_navigation_names_every_published_page(self) -> None:
        """A missing navigation entry makes a complete page undiscoverable."""
        config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")

        for page in ("index.md", "usage/native-fdr.md", "reference/native-fdr.md"):
            self.assertIn(page, config)
        self.assertIn("validation:", config)
        self.assertIn("links:", config)

    def test_documentation_states_the_supported_format_and_capture_boundary(self) -> None:
        """Users must not infer a v3 writer or bundled simulator integration."""
        text = self._published_text()

        for required in (
            "FDR v3 and v4",
            "canonical v4",
            "lossy projection",
            "explicit opt-in",
            "standard library",
            "push-first",
            "session.record(sample)",
            "capture adapters are not bundled",
            "cadence scheduling",
            "connections",
            "plugin lifecycle",
            "does not include a live-record command",
            "ARINC",
            "FOQA",
        ):
            self.assertIn(required, text)

    def test_documentation_covers_storage_config_geojson_and_xppython3(self) -> None:
        """The operational information must be present where an adopter can find it."""
        text = self._published_text()

        for required in (
            "Output/FDR files",
            "xplane-fdau-YYYYMMDDTHHMMSSffffffZ.fdr",
            "fdr-record-config-v1.schema.json",
            "custom DataRefs",
            "[longitude, latitude]",
            "MSL",
            "2D",
            "partial",
            "overwrite",
            "XPPython3",
            "unreleased",
            "inspect",
            "validate",
            "to-geojson",
        ):
            self.assertIn(required, text)

    def test_recording_examples_construct_semantic_inputs(self) -> None:
        """Callback examples need runnable models, not undefined placeholders."""
        guide = self._read_required_text(ROOT / "docs/usage/native-fdr.md")

        for required in (
            "FDRRecordingDefinition(",
            "FDRSample(time(12), -87.9, 41.9, 700, 270, 2, -1, (), ())",
            "session.record_from((sample,))",
        ):
            self.assertIn(required, guide)

    def test_partial_recovery_distinguishes_publication_from_cleanup_failure(self) -> None:
        """Callers must not retry publication after the final artifact was linked."""
        guide = self._read_required_text(ROOT / "docs/usage/native-fdr.md")
        prose = " ".join(guide.split())

        for required in (
            "Before publication",
            "never creates the requested final artifact",
            "After publication",
            "cleanup-specific `FDROutputError`",
            "retains both the final artifact and the partial artifact",
            "must not blindly retry publication",
        ):
            self.assertIn(required, prose)

    def test_documented_schema_url_has_a_published_schema_artifact(self) -> None:
        """The schema URL in a user configuration must not lead to a Pages 404."""
        published = ROOT / "docs/schemas/fdr-record-config-v1.schema.json"
        packaged = ROOT / "src/xplane_fdau/formats/xplane_fdr/schemas/fdr-record-config-v1.schema.json"

        self.assertTrue(published.is_file())
        self.assertEqual(packaged.read_bytes(), published.read_bytes())
        guide = (ROOT / "docs/usage/native-fdr.md").read_text(encoding="utf-8")
        self.assertIn(
            "blob/main/src/xplane_fdau/formats/xplane_fdr/schemas/fdr-record-config-v1.schema.json",
            guide,
        )

    def test_active_documentation_uses_the_fdau_native_projection_boundary(self) -> None:
        """Users need the nested native-format and sink entry points."""
        text = self._published_text()

        for required in (
            "xplane-fdau",
            "xplane_fdau.formats.xplane_fdr",
            "xplane_fdau.sinks.xplane_fdr",
            "xplane-fdau fdr inspect",
            "xplane-fdau fdr validate",
            "xplane-fdau fdr to-geojson",
            "lossy projection",
            "canonical FDAU archive",
            "standard library",
        ):
            self.assertIn(required, text)

    def test_imported_architecture_documents_retain_their_recorded_bytes(self) -> None:
        """The copied q4xpcc architecture references are immutable provenance."""
        expected_hashes = {
            "xplane12_virtual_fdau_ecosystem_design.md": "fc0fe7c0c6c37e51f52dec2781ce840dec729365754f9afce3b308306ae54480",
            "xplane12_foqa_fdr_addon_design_spec_v2.md": "9333d74bdb2ffeb9a8d21fdf508393289bf1e230f775f55cd36a5ae01dbd23ad",
        }

        for filename, expected_hash in expected_hashes.items():
            document = ROOT / "docs/architecture" / filename
            self.assertTrue(document.is_file())
            self.assertEqual(expected_hash, hashlib.sha256(document.read_bytes()).hexdigest())

    def test_active_surfaces_do_not_promise_the_unreleased_fdr_identity(self) -> None:
        """The former identity remains historical material, not an active contract."""
        active_paths = [
            ROOT / "README.md",
            ROOT / "mkdocs.yml",
            ROOT / "pyproject.toml",
            ROOT / ".pre-commit-config.yaml",
            ROOT / "AGENTS.md",
            ROOT / "BACKLOG.md",
            ROOT / "CHANGELOG.md",
            ROOT / "HANDOFF.md",
            ROOT / "docs/index.md",
            ROOT / "docs/usage/native-fdr.md",
            ROOT / "docs/reference/native-fdr.md",
            ROOT / "docs/schemas/fdr-record-config-v1.schema.json",
        ]
        active_paths.extend((ROOT / ".codex/skills").glob("*/SKILL.md"))
        active_paths.extend((ROOT / ".github/workflows").glob("*.yml"))
        active_paths.extend((ROOT / "tools").glob("*.py"))

        active_text = "\n".join(self._read_required_text(path) for path in active_paths)
        for required in (
            "https://github.com/tvproductions/xplane-fdau",
            "xplane-fdau",
            "xplane_fdau",
        ):
            self.assertIn(required, active_text)

        for path in active_paths:
            text = self._read_required_text(path)
            self.assertNotIn("https://github.com/tvproductions/xplane-fdr", text, path)
            self.assertNotIn("xplane-fdr =", text, path)
            self.assertNotIn("xplane-fdr inspect", text, path)
            self.assertNotIn("xplane-fdr validate", text, path)
            self.assertNotIn("xplane-fdr to-geojson", text, path)

    def test_migration_closeout_preserves_the_unreleased_next_contract_boundary(self) -> None:
        """The next agent must not release or skip the canonical contract sequence."""
        handoff = self._read_required_text(ROOT / "HANDOFF.md")
        changelog = self._read_required_text(ROOT / "CHANGELOG.md")
        backlog = self._read_required_text(ROOT / "BACKLOG.md")
        backlog_prose = " ".join(backlog.split())

        for required in (
            "Identity and native-FDR-kernel migration: implemented and verified, but unreleased.",
            "Completed implementation plan",
            "measurement, binding, observation, sample, frame, timing, and quality contracts",
            "ARINC",
            "FDM/FOQA",
        ):
            self.assertIn(required, handoff)
        self.assertIn("## 0.1.0 (Unreleased)", changelog)
        self.assertNotIn("## 0.1.0 (Released)", changelog)
        self.assertIn("Deliver the canonical contract kernel through `C4.4`", backlog_prose)
        self.assertIn("C4.4 is the release readiness milestone", backlog_prose)

    def _published_text(self) -> str:
        paths = (
            ROOT / "README.md",
            ROOT / "docs/index.md",
            ROOT / "docs/usage/native-fdr.md",
            ROOT / "docs/reference/native-fdr.md",
        )
        return "\n".join(self._read_required_text(path) for path in paths)

    def _read_required_text(self, path: Path) -> str:
        self.assertTrue(path.is_file(), path)
        return path.read_text(encoding="utf-8")

    def test_measurement_catalog_schema_is_published_at_its_declared_id(self) -> None:
        import json

        packaged = ROOT / "src/xplane_fdau/schemas/measurement-catalog-v1.schema.json"
        published = ROOT / "docs/schemas/measurement-catalog-v1.schema.json"
        self.assertEqual(packaged.read_bytes(), published.read_bytes())
        schema = json.loads(packaged.read_bytes())
        self.assertEqual("https://tvproductions.github.io/xplane-fdau/schemas/measurement-catalog-v1.schema.json", schema["$id"])

    def test_measurement_catalog_guide_example_and_schema_link(self) -> None:
        import re

        from xplane_fdau.measurements import MeasurementCatalog

        page = ROOT / "docs/reference/measurement-catalogs.md"
        self.assertTrue(page.is_file(), "catalog guide is missing")
        text = page.read_text(encoding="utf-8")
        namespace: dict[str, object] = {}
        examples = re.findall(r"```python\n(.*?)```", text, re.DOTALL)
        self.assertTrue(examples)
        for example in examples:
            exec(compile(example, str(page), "exec"), namespace)
        self.assertIsInstance(namespace["loaded"], MeasurementCatalog)
        self.assertEqual(namespace["reference_before"], namespace["reference_after"])
        self.assertEqual((ROOT / "src/xplane_fdau/schemas/measurement-catalog-v1.schema.json").read_bytes(), namespace["schema_bytes"])
        links = re.findall(r"\]\(([^)]+measurement-catalog-v1.schema.json)\)", text)
        self.assertTrue(links)
        for target in links:
            self.assertTrue((page.parent / target).resolve().is_file())
