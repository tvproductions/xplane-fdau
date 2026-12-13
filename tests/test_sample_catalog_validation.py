"""Catalog-selected validation of normalized sample evidence."""

from __future__ import annotations

import math
import unittest
from dataclasses import replace
from typing import Any

from xplane_fdau.acquisition import AppliedTransform, MeasurementSample, Normalization, RawValueEvidence, validate_sample
from xplane_fdau.acquisition._sample_catalog import _validate_sample_catalog
from xplane_fdau.contracts import ContractValidationError, InlineValue, PayloadReference, UnitSpec
from xplane_fdau.measurements import EnumerationMember, EnumerationSpec, NumericSpec

from .binding_catalog_support import catalog as binding_catalog
from .binding_support import algorithm, failure, source, transform, transform_input, unit
from .measurement_catalog_support import catalog as measurement_catalog
from .sample_validation_support import inline, observation, pinned_sample
from .test_binding_catalog_validation import compatible, measurement, reference


def succeeded(selected: Any, kind: str, value: object, **fields: Any) -> Normalization:
    return Normalization(kind="succeeded", unit=selected.unit, value=InlineValue(representation=kind, value=value, **fields))


class SampleCatalogTests(unittest.TestCase):
    def rejected(self, sample: MeasurementSample, selected: Any, binding: Any, path: str) -> ContractValidationError:
        with self.assertRaises(ContractValidationError) as caught:
            _validate_sample_catalog(sample, selected, binding, path="/samples/2")
        self.assertEqual("/samples/2" + path, caught.exception.path)
        self.assertEqual(sample.contract_family, caught.exception.contract_family)
        self.assertEqual(sample.sample_id, caught.exception.identity)
        return caught.exception

    def test_selected_binding_compatibility_and_authorization(self) -> None:
        selected = measurement()
        binding = compatible(selected)
        sample = pinned_sample(selected, binding)
        self.assertIsNone(_validate_sample_catalog(sample, selected, binding, path=""))
        self.rejected(
            replace(sample, applied_transforms=(AppliedTransform(step_id="test.extra", algorithm=algorithm()),)), selected, binding, "/applied_transforms"
        )
        for changed in (
            replace(binding, measurement_ref=reference(replace(selected, definition_revision=2))),
            replace(binding, source=replace(binding.source, native_unit=unit())),
            replace(binding, failure_policy=failure(stale="accept_flagged")),
            replace(compatible(selected, transformed=True), transforms=(transform(output_unit=unit()),)),
        ):
            with self.subTest(binding=changed.content_hash):
                self.rejected(pinned_sample(selected, changed), selected, changed, "/binding_ref")
        self.rejected(replace(sample, validity="invalid"), selected, binding, "/validity")
        self.rejected(replace(sample, quality=("rounded",)), selected, binding, "/quality/0")

    def test_representation_shape_and_unit(self) -> None:
        for kind, element, value, wrong, location in (
            ("real", None, 1.0, ("integer", 1, {}), "/representation"),
            ("vector", None, (1.0, 2.0), ("vector", (1.0,), {}), "/value"),
            ("fixed_array", "integer", (1, 2), ("fixed_array", (1.0, 2.0), {"element_representation": "real"}), "/element_representation"),
            ("variable_array", "integer", (), ("variable_array", (1, 2, 3), {"element_representation": "integer"}), "/value"),
        ):
            with self.subTest(representation=kind):
                selected = measurement(kind, element)
                binding = compatible(selected)
                fields = {} if element is None else {"element_representation": element}
                sample = pinned_sample(selected, binding, normalization=succeeded(selected, kind, value, **fields))
                self.assertIsNone(_validate_sample_catalog(sample, selected, binding, path=""))
                wrong_kind, wrong_value, wrong_fields = wrong
                invalid = replace(sample, normalization=succeeded(selected, wrong_kind, wrong_value, **wrong_fields))
                self.rejected(invalid, selected, binding, "/normalization/value" + location)
        selected = measurement(unit=UnitSpec(kind="unit", quantity_id="test.length", unit_id="test.feet"))
        binding = compatible(selected)
        sample = pinned_sample(selected, binding)
        invalid = replace(sample, normalization=replace(sample.normalization, unit=UnitSpec(kind="unitless")))
        self.rejected(invalid, selected, binding, "/normalization/unit")

    def test_normalized_payload_allow_lists(self) -> None:
        selected = measurement("referenced_bytes")
        payload = PayloadReference(media_type="application/octet-stream", byte_length=3, sha256="1" * 64, storage_role="test.raw", retention_status="retained")
        for transformed in (False, True):
            with self.subTest(transformed=transformed):
                binding = compatible(selected, transformed=transformed)
                sample = pinned_sample(selected, binding, normalization=Normalization(kind="succeeded", payload=payload, unit=selected.unit))
                self.assertIsNone(_validate_sample_catalog(sample, selected, binding, path=""))
                self.rejected(pinned_sample(selected, binding), selected, binding, "/normalization/value/representation")
                for name, value in (("media_type", "image/png"), ("storage_role", "test.other")):
                    changed = replace(sample, normalization=replace(sample.normalization, payload=replace(payload, **{name: value})))
                    self.rejected(changed, selected, binding, f"/normalization/payload/{name}")

    def test_normalized_enumerations(self) -> None:
        enumeration = EnumerationSpec(members=tuple(EnumerationMember(code=f"test.{kind}", label=kind, kind=kind) for kind in ("known", "reserved", "unknown")))
        for kind in ("enumeration", "variable_array"):
            with self.subTest(representation=kind):
                is_array = kind == "variable_array"
                fields = {"element_representation": "enumeration"} if is_array else {}
                selected = measurement(kind, "enumeration" if is_array else None, enumeration=enumeration)
                binding = compatible(selected)
                for code in ("known", "unknown", "reserved", "undeclared"):
                    value = ("test.known", f"test.{code}") if is_array else f"test.{code}"
                    sample = pinned_sample(selected, binding, normalization=succeeded(selected, kind, value, **fields))
                    if code in ("known", "unknown"):
                        self.assertIsNone(_validate_sample_catalog(sample, selected, binding, path=""))
                    else:
                        self.rejected(sample, selected, binding, "/normalization/value/value" + ("/1" if is_array else ""))

    def test_range_and_saturation_use_exact_values_and_inclusive_bounds(self) -> None:
        for kind, bound, too_high, resolution in (("integer", 2**53 + 1, 2**53 + 2, 1), ("real", 2.0, math.nextafter(2.0, math.inf), 1.0)):
            with self.subTest(representation=kind):
                selected = measurement(
                    kind,
                    numeric=NumericSpec(storage_precision_bits=64, resolution=resolution, minimum=resolution, maximum=bound),
                    allowed_quality=("out_of_declared_range", "saturated"),
                )
                binding = compatible(selected)
                sample = pinned_sample(selected, binding, normalization=succeeded(selected, kind, bound))
                self.assertIsNone(_validate_sample_catalog(sample, selected, binding, path=""))
                at_minimum = replace(sample, normalization=succeeded(selected, kind, resolution))
                self.assertIsNone(_validate_sample_catalog(at_minimum, selected, binding, path=""))
                self.assertIsNone(_validate_sample_catalog(replace(sample, quality=("saturated",)), selected, binding, path=""))
                self.rejected(replace(sample, quality=("out_of_declared_range",)), selected, binding, "/quality/0")
                outside = replace(sample, normalization=succeeded(selected, kind, too_high))
                self.rejected(outside, selected, binding, "/normalization/value/value")
                self.assertIsNone(_validate_sample_catalog(replace(outside, quality=("out_of_declared_range",)), selected, binding, path=""))
        selected = measurement(
            "fixed_array",
            "integer",
            numeric=NumericSpec(storage_precision_bits=64, resolution=1, minimum=0, maximum=9),
            allowed_quality=("out_of_declared_range", "saturated"),
        )
        binding = compatible(selected)
        sample = pinned_sample(selected, binding, normalization=succeeded(selected, "fixed_array", (2, 10), element_representation="integer"))
        self.rejected(sample, selected, binding, "/normalization/value/value/1")
        interior = replace(sample, normalization=succeeded(selected, "fixed_array", (2, 8), element_representation="integer"), quality=("saturated",))
        self.rejected(interior, selected, binding, "/quality/0")
        no_bounds = replace(selected, numeric=NumericSpec(storage_precision_bits=64, resolution=1))
        no_bounds_binding = compatible(no_bounds)
        repinned = replace(interior, measurement_ref=reference(no_bounds), binding_ref=reference(no_bounds_binding))
        self.rejected(repinned, no_bounds, no_bounds_binding, "/quality/0")

    def test_nonnumeric_sample_cannot_corroborate_range_or_saturation(self) -> None:
        flags = ("out_of_declared_range", "saturated")
        selected = measurement("boolean", allowed_quality=flags)
        binding = compatible(selected)
        value = InlineValue(representation="boolean", value=False)
        raw = observation(binding.source, observed_representation="boolean", value_evidence=RawValueEvidence(kind="inline", value=value))
        sample = pinned_sample(
            selected,
            binding,
            normalization=Normalization(kind="succeeded", value=value, unit=selected.unit),
            observation_lineage=(inline(raw),),
        )
        catalogs = (measurement_catalog(definitions=[selected]), binding_catalog(definitions=[binding]))
        self.assertIsNone(validate_sample(sample, *catalogs))
        for flag in flags:
            with self.subTest(flag=flag):
                with self.assertRaises(ContractValidationError) as caught:
                    validate_sample(replace(sample, quality=(flag,)), *catalogs)
                self.assertEqual("/quality/0", caught.exception.path)
                self.assertEqual(sample.sample_id, caught.exception.identity)

    def test_normalization_unit_precedes_unsupported_quality_assertion(self) -> None:
        selected = measurement(
            unit=unit(),
            numeric=NumericSpec(storage_precision_bits=64, resolution=1.0, minimum=0.0, maximum=2.0),
            allowed_quality=("out_of_declared_range",),
        )
        binding = compatible(selected)
        sample = pinned_sample(selected, binding, quality=("out_of_declared_range",))
        wrong_unit = replace(sample, normalization=replace(sample.normalization, unit=UnitSpec(kind="unitless")))
        catalogs = (measurement_catalog(definitions=[selected]), binding_catalog(definitions=[binding]))
        with self.assertRaises(ContractValidationError) as caught:
            validate_sample(wrong_unit, *catalogs)
        self.assertEqual("/normalization/unit", caught.exception.path)
        self.assertEqual(sample.sample_id, caught.exception.identity)

    def test_transform_prefix_and_exact_algorithm_parameters(self) -> None:
        selected = measurement(unit=unit(), allowed_quality=("conversion_failed",))
        first = transform(step_id="test.first", algorithm=algorithm(parameters={"test.scale": 1}))
        second = transform(step_id="test.second", algorithm=first.algorithm, inputs=(transform_input(input_id=first.step_id),))
        binding = compatible(selected)
        binding = replace(binding, source=source(), transforms=(first, second))
        sample = pinned_sample(selected, binding)
        self.assertIsNone(_validate_sample_catalog(sample, selected, binding, path=""))
        self.rejected(replace(sample, applied_transforms=sample.applied_transforms[:1]), selected, binding, "/applied_transforms")
        self.rejected(replace(sample, applied_transforms=sample.applied_transforms[::-1]), selected, binding, "/applied_transforms/0/step_id")
        for name, value in (("definition_revision", 2), ("definition_hash", "b" * 64), ("parameters", {"test.scale": 1.0})):
            changed = AppliedTransform(step_id=first.step_id, algorithm=replace(first.algorithm, **{name: value}))
            invalid = replace(sample, applied_transforms=(changed, sample.applied_transforms[1]))
            self.rejected(invalid, selected, binding, f"/applied_transforms/0/algorithm/{name}")
        for step_id, prefix in ((first.step_id, ()), (second.step_id, sample.applied_transforms[:1])):
            normalization = Normalization(kind="absent", reason="normalization_failed", failed_step_id=step_id)
            failed = replace(sample, normalization=normalization, applied_transforms=prefix, quality=("conversion_failed",))
            self.assertIsNone(_validate_sample_catalog(failed, selected, binding, path=""))
        self.rejected(replace(failed, applied_transforms=()), selected, binding, "/applied_transforms")
        invalid = replace(failed, normalization=replace(failed.normalization, failed_step_id="test.missing"))
        self.rejected(invalid, selected, binding, "/normalization/failed_step_id")
