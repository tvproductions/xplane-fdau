"""Resolution, source evidence, exact timing, and failure dispositions."""

from __future__ import annotations

import unittest
from collections.abc import Callable
from dataclasses import replace
from typing import Any, cast

from xplane_fdau.acquisition import MeasurementSample, Normalization, ObservationLineage, RawObservation, RawValueEvidence
from xplane_fdau.acquisition._sample_evidence import _validate_sample_evidence
from xplane_fdau.acquisition._sample_lineage import _resolve_observation_lineage
from xplane_fdau.bindings import BindingInputRef, CompanionRole, CompanionSource, SourceBindingDefinition
from xplane_fdau.contracts import ClockAnchor, ContractValidationError, InlineValue, PayloadReference, RepresentationSpec, ShapeSpec
from xplane_fdau.contracts.values import _OMITTED
from xplane_fdau.measurements import ApplicabilitySelector, FreshnessSpec, MeasurementDefinition

from .binding_support import failure, source, transform, transform_input, unit
from .raw_observation_support import uid
from .sample_validation_support import inline, observation, pinned_sample, record_pin
from .test_binding_catalog_validation import compatible, measurement


def referenced(raw: RawObservation) -> ObservationLineage:
    return ObservationLineage(kind="reference", observation_ref=record_pin(raw))


def raw_absent(binding: SourceBindingDefinition, condition: str, *, status: str | None = None, **changes: Any) -> RawObservation:
    return observation(
        binding.source,
        status=status or condition,
        diagnostic="Synthetic missing input",
        value_evidence=RawValueEvidence(kind="absent", reason=condition),
        **changes,
    )


def array_mismatch(
    *, transformed: bool = False, disposition: str = "accept_flagged"
) -> tuple[MeasurementSample, MeasurementDefinition, SourceBindingDefinition]:
    representation = RepresentationSpec(kind="fixed_array", element_representation="real", length=4)
    selected = measurement("fixed_array", "real", representation=representation, unit=unit(), allowed_quality=("type_mismatch",))
    primary = source(declared_representation="fixed_array", declared_element_representation="real", declared_shape=ShapeSpec(kind="fixed", length=4))
    binding = replace(compatible(selected), source=primary, failure_policy=failure(type_mismatch=disposition))
    if transformed:
        input_decl = transform_input(representation="fixed_array", element_representation="real", shape=primary.declared_shape)
        step = transform(inputs=(input_decl,), output_representation="fixed_array", output_element_representation="real", output_shape=primary.declared_shape)
        binding = replace(binding, transforms=(step,))
    raw = observation(
        primary,
        observed_representation="fixed_array",
        observed_element_representation="real",
        observed_shape=(3,),
        value_evidence=RawValueEvidence(kind="inline", value=InlineValue(representation="fixed_array", element_representation="real", value=(1.0, 2.0, 3.0))),
    )
    normalization = Normalization(
        kind="succeeded", unit=selected.unit, value=InlineValue(representation="fixed_array", element_representation="real", value=(1.0, 2.0, 3.0, 4.0))
    )
    if disposition == "accept_raw_only":
        normalization = Normalization(kind="absent", reason="normalization_not_attempted", input_id="binding.primary", condition="type_mismatch")
    sample = pinned_sample(selected, binding, normalization=normalization, observation_lineage=(inline(raw),), quality=("type_mismatch",))
    return sample, cast(MeasurementDefinition, selected), cast(SourceBindingDefinition, binding)


class SampleLineageTests(unittest.TestCase):
    def rejected(self, sample: MeasurementSample, operation: Callable[[], object], path: str) -> None:
        with self.assertRaises(ContractValidationError) as caught:
            operation()
        self.assertEqual(path, caught.exception.path)
        self.assertEqual(sample.sample_id, caught.exception.identity)
        self.assertEqual(sample.contract_family, caught.exception.contract_family)

    def evaluate(self, sample: MeasurementSample, selected: MeasurementDefinition, binding: SourceBindingDefinition, *observations: RawObservation) -> None:
        resolved = _resolve_observation_lineage(sample, binding, {item.observation_id: item for item in observations}, path="")
        _validate_sample_evidence(sample, selected, binding, resolved, path="")

    def reject_evidence(
        self, sample: MeasurementSample, selected: MeasurementDefinition, binding: SourceBindingDefinition, path: str, *observations: RawObservation
    ) -> None:
        self.rejected(sample, lambda: self.evaluate(sample, selected, binding, *observations), path)

    def reject_lineage(self, sample: MeasurementSample, binding: SourceBindingDefinition, path: str) -> None:
        self.rejected(sample, lambda: _resolve_observation_lineage(sample, binding, {}, path=""), path)

    def test_inline_and_pinned_primary_and_source_identity(self) -> None:
        selected = measurement(unit=unit())
        binding = compatible(selected)
        raw = observation(binding.source)
        sample = pinned_sample(selected, binding)
        self.assertEqual((("binding.primary", raw),), _resolve_observation_lineage(sample, binding, {}, path=""))
        sample = replace(sample, observation_lineage=(referenced(raw),))
        self.evaluate(sample, selected, binding, raw)
        ref_path = "/observation_lineage/0/observation_ref"
        self.reject_evidence(sample, selected, binding, ref_path)
        changed = replace(raw, sequence=1)
        self.reject_evidence(sample, selected, binding, ref_path + "/content_hash", changed)
        for name, change in (
            ("provider", replace(raw.provider, provider_version="2")),
            ("adapter", replace(raw.adapter, adapter_version="2")),
            ("resource_kind", "test.other"),
            ("resource_id", "test.other"),
            ("resource_selection", {"kind": "index", "index": 1}),
        ):
            with self.subTest(field=name):
                invalid = replace(sample, observation_lineage=(inline(replace(raw, **{name: change})),))
                self.reject_evidence(invalid, selected, binding, "/observation_lineage/0/observation/" + name)

    def test_required_and_optional_dependency_and_companion_order(self) -> None:
        selected = measurement(unit=unit())
        definitions = tuple(source(resource_id=f"test.source_{index}") for index in range(6))
        deps = tuple(BindingInputRef(input_id=f"test.dep_{index}", source=definitions[index], required=index in (1, 3)) for index in range(4))
        companions = tuple(CompanionSource(input_id=f"test.companion_{index}", source=definitions[index], role=CompanionRole.STATUS) for index in (4, 5))
        binding = compatible(selected, transformed=True, dependencies=deps, companions=companions)
        primary = observation(binding.source)
        records = tuple(observation(item, observation_id=uid(index + 10)) for index, item in enumerate(definitions))
        required_absent = replace(records[1], status="unavailable", value_evidence=RawValueEvidence(kind="absent", reason="unavailable"))
        candidates = (primary, required_absent, records[3], records[0], records[4], records[5])
        sample = pinned_sample(selected, binding, observation_lineage=tuple(map(inline, candidates)))
        resolved = _resolve_observation_lineage(sample, binding, {}, path="")
        self.assertEqual(
            ("binding.primary", "test.dep_1", "test.dep_3", "test.dep_0", "test.companion_4", "test.companion_5"), tuple(item[0] for item in resolved)
        )
        for changed, suffix in (
            ((primary, required_absent), ""),
            ((primary, records[3], required_absent), "/1"),
            ((primary, required_absent, records[3], records[5], records[4]), "/4"),
            ((primary, required_absent, records[3], replace(records[3], observation_id=uid(30))), "/3"),
        ):
            invalid = replace(sample, observation_lineage=tuple(map(inline, changed)))
            self.reject_lineage(invalid, binding, "/observation_lineage" + suffix)

    def test_raw_payload_allow_lists_use_only_media_type_and_role(self) -> None:
        selected = measurement("referenced_bytes")
        binding = compatible(selected)
        evidence = PayloadReference(
            media_type="application/octet-stream", byte_length=70, sha256="2" * 64, storage_role="test.raw", retention_status="unverified"
        )
        raw = observation(binding.source, observed_representation="referenced_bytes", value_evidence=RawValueEvidence(kind="payload", payload=evidence))
        sample = pinned_sample(
            selected, binding, observation_lineage=(inline(raw),), normalization=Normalization(kind="succeeded", payload=evidence, unit=selected.unit)
        )
        self.evaluate(sample, selected, binding)
        for key, value in (("media_type", "image/png"), ("storage_role", "test.other")):
            changed = replace(raw, value_evidence=RawValueEvidence(kind="payload", payload=replace(evidence, **{key: value})))
            invalid = replace(sample, observation_lineage=(inline(changed),))
            self.reject_evidence(invalid, selected, binding, f"/observation_lineage/0/observation/value_evidence/payload/{key}")
        direct = compatible(measurement())
        invalid = replace(
            sample, observation_lineage=(inline(observation(direct.source, observed_representation="referenced_bytes", value_evidence=raw.value_evidence)),)
        )
        self.reject_evidence(invalid, selected, direct, "/observation_lineage/0/observation/observed_representation")

    def test_exact_age_fresh_boundary_and_stale_threshold(self) -> None:
        selected = measurement(freshness=FreshnessSpec(fresh_for_ns=10, stale_after_ns=20), allowed_quality=("stale",), allowed_validity=("unknown", "valid"))
        binding = compatible(selected, failure_policy=failure(stale="accept_flagged"))
        raw = observation(binding.source)
        for lineage in (inline(raw), referenced(raw)):
            for age, validity, quality in ((0, "valid", ()), (10, "valid", ()), (11, "unknown", ()), (20, "unknown", ()), (21, "unknown", ("stale",))):
                with self.subTest(kind=lineage.kind, age=age):
                    sample = pinned_sample(
                        selected,
                        binding,
                        observation_lineage=(lineage,),
                        evaluation_reading=replace(raw.timing.receipt_reading, value=age),
                        freshness_age_ns=age,
                        validity=validity,
                        quality=quality,
                    )
                    self.evaluate(sample, selected, binding, raw)
                    wrong_age = replace(sample, freshness_age_ns=age + 1)
                    self.reject_evidence(wrong_age, selected, binding, "/freshness_age_ns", raw)
        for age, validity, quality, path in ((11, "valid", (), "/validity"), (21, "unknown", (), "/quality"), (20, "unknown", ("stale",), "/quality/0")):
            sample = pinned_sample(
                selected, binding, evaluation_reading=replace(raw.timing.receipt_reading, value=age), freshness_age_ns=age, validity=validity, quality=quality
            )
            self.reject_evidence(sample, selected, binding, path)
        absent_age = pinned_sample(selected, binding, freshness_age_ns=_OMITTED)
        self.reject_evidence(absent_age, selected, binding, "/freshness_age_ns")

    def test_clock_conflicts_fractional_negative_and_overflowing_ages(self) -> None:
        selected = measurement()
        binding = compatible(selected)
        raw = observation(binding.source)
        clock = raw.timing.receipt_clock
        for changes in ({"unit": "microsecond"}, {"resolution": 100}):
            sample = pinned_sample(selected, binding, evaluation_clock=replace(clock, **changes))
            self.reject_evidence(sample, selected, binding, "/observation_lineage/0/observation/timing/receipt_clock")
        for declaration, reading in (
            (clock, -1),
            (replace(clock, unit="tick", tick_period={"numerator_ns": 1, "denominator": 2}), 1),
            (replace(clock, unit="microsecond"), 2**63 - 1),
        ):
            same_clock_raw = replace(raw, timing=replace(raw.timing, receipt_clock=declaration))
            sample = pinned_sample(
                selected,
                binding,
                observation_lineage=(inline(same_clock_raw),),
                evaluation_clock=declaration,
                evaluation_reading=replace(raw.timing.receipt_reading, value=reading),
            )
            self.reject_evidence(sample, selected, binding, "/observation_lineage/0/observation/timing/receipt_reading")

    def test_fresh_only_and_stale_only(self) -> None:
        for threshold in (FreshnessSpec(fresh_for_ns=10), FreshnessSpec(stale_after_ns=10)):
            selected = measurement(freshness=threshold, allowed_validity=("unknown", "valid"))
            binding = compatible(selected)
            raw = observation(binding.source)
            sample = pinned_sample(selected, binding, evaluation_reading=replace(raw.timing.receipt_reading, value=11), freshness_age_ns=11)
            if threshold.stale_after_ns is _OMITTED:
                self.evaluate(sample, selected, binding)
            else:
                self.reject_evidence(sample, selected, binding, "/observation_lineage/0/observation")

    def test_variable_bounds_and_observed_element_types(self) -> None:
        selected = measurement("variable_array", "integer", allowed_quality=("type_mismatch",))
        binding = compatible(selected, failure_policy=failure(type_mismatch="accept_raw_only"))
        normal = Normalization(
            kind="succeeded", unit=selected.unit, value=InlineValue(representation="variable_array", element_representation="integer", value=())
        )
        for element, elements in (("integer", ()), ("integer", (1, 2, 3)), ("real", (1.0,))):
            value = InlineValue(representation="variable_array", element_representation=element, value=elements)
            raw = observation(
                binding.source,
                observed_representation="variable_array",
                observed_element_representation=element,
                observed_shape=(len(elements),),
                value_evidence=RawValueEvidence(kind="inline", value=value),
            )
            matched = not elements
            absent = Normalization(kind="absent", reason="normalization_not_attempted", input_id="binding.primary", condition="type_mismatch")
            sample = pinned_sample(
                selected,
                binding,
                observation_lineage=(inline(raw),),
                normalization=normal if matched else absent,
                quality=() if matched else ("type_mismatch",),
            )
            self.evaluate(sample, selected, binding)

    def test_primary_status_error_precedes_later_clock_conflict(self) -> None:
        selected = measurement(allowed_quality=("type_mismatch",))
        other = source(resource_id="test.other")
        binding = compatible(selected, companions=(CompanionSource(input_id="test.status", source=other, role=CompanionRole.STATUS),))
        primary = observation(binding.source, status="type_mismatch", diagnostic="Synthetic mismatch")
        companion = observation(other, observation_id=uid(102))
        different_clock = replace(companion.timing.receipt_clock, resolution=companion.timing.receipt_clock.resolution + 1)
        inconsistent = replace(companion, timing=replace(companion.timing, receipt_clock=different_clock))
        sample = pinned_sample(selected, binding, observation_lineage=(inline(primary), inline(inconsistent)), quality=("type_mismatch",))
        self.reject_evidence(sample, selected, binding, "/observation_lineage/0/observation/status")

    def test_foreign_primary_and_stale_companion_or_dependency(self) -> None:
        selected = measurement(
            unit=unit(), freshness=FreshnessSpec(fresh_for_ns=10, stale_after_ns=20), allowed_quality=("stale",), allowed_validity=("unknown", "valid")
        )
        other = source(resource_id="test.other")
        for is_companion in (False, True):
            key = "companions" if is_companion else "dependencies"
            entry = (
                CompanionSource(input_id="test.input", role=CompanionRole.STATUS, source=other)
                if is_companion
                else BindingInputRef(input_id="test.input", source=other, required=True)
            )
            binding = compatible(selected, transformed=True, failure_policy=failure(stale="accept_flagged"), **{key: (entry,)})
            raw = observation(binding.source)
            foreign_id = uid(101)
            foreign_reading = replace(raw.timing.receipt_reading, clock_domain_id=foreign_id)
            foreign = replace(
                raw,
                timing=replace(
                    raw.timing,
                    receipt_clock=replace(raw.timing.receipt_clock, clock_domain_id=foreign_id),
                    receipt_reading=foreign_reading,
                    receipt_anchor=ClockAnchor(monotonic_reading=foreign_reading, utc=raw.timing.receipt_utc, uncertainty_ns=1),
                ),
            )
            other_raw = observation(other, observation_id=uid(102))
            reading = replace(raw.timing.receipt_reading, value=21)
            sample = pinned_sample(
                selected,
                binding,
                observation_lineage=(inline(foreign), inline(other_raw)),
                evaluation_reading=reading,
                freshness_age_ns=_OMITTED,
                quality=("stale",),
            )
            self.evaluate(sample, selected, binding)
            missing_flag = replace(sample, quality=(), observation_lineage=(inline(foreign), inline(other_raw)))
            self.reject_evidence(missing_flag, selected, binding, "/quality")
            claimed_age = replace(sample, freshness_age_ns=0)
            self.reject_evidence(claimed_age, selected, binding, "/freshness_age_ns")
            claimed_valid = replace(sample, evaluation_reading=raw.timing.receipt_reading, validity="valid", quality=())
            self.reject_evidence(claimed_valid, selected, binding, "/validity")
            exact_primary = replace(raw, timing=replace(raw.timing, receipt_reading=reading))
            independent_producer = replace(sample.producer, producer_instance_id=uid(103))
            same_domain = replace(sample, producer=independent_producer, observation_lineage=(inline(exact_primary), inline(other_raw)), freshness_age_ns=0)
            self.evaluate(same_domain, selected, binding)

    def test_applicability_precedence_and_conflicts(self) -> None:
        aircraft = ApplicabilitySelector(class_id="test.aircraft", value="A")
        version = ApplicabilitySelector(class_id="test.sim_version", value="12")
        selected = measurement(unit=unit(), applicability=(aircraft,), allowed_validity=("not_applicable", "unknown", "valid"))
        other = source(resource_id="test.other")
        companion = CompanionSource(input_id="test.status", role=CompanionRole.STATUS, source=other)
        binding = compatible(selected, applicability=(aircraft, version), companions=(companion,))
        primary = observation(binding.source, applicability_context=(aircraft,))
        companion_raw = observation(other, observation_id=uid(20), applicability_context=(version,))
        sample = pinned_sample(selected, binding, observation_lineage=(inline(primary), inline(companion_raw)))
        self.evaluate(sample, selected, binding)
        self.rejected(sample, lambda: self.evaluate(replace(sample, validity="valid"), selected, binding), "/validity")
        excluded = replace(primary, applicability_context=(replace(aircraft, value="B"),))
        wrong = replace(sample, observation_lineage=(inline(excluded), inline(companion_raw)))
        self.reject_evidence(wrong, selected, binding, "/validity")
        absent = Normalization(kind="absent", reason="not_applicable")
        decision = replace(wrong, normalization=absent, validity="not_applicable")
        self.evaluate(decision, selected, binding)
        self.evaluate(
            replace(
                decision,
                observation_lineage=(inline(replace(excluded, applicability_context=(*excluded.applicability_context, version))), inline(companion_raw)),
            ),
            selected,
            binding,
        )
        for context in ((), (aircraft,), (aircraft, version)):
            invalid = replace(decision, observation_lineage=(inline(replace(primary, applicability_context=context)),))
            self.reject_evidence(invalid, selected, binding, "/validity")
        conflicting = replace(decision, observation_lineage=(inline(excluded), inline(replace(companion_raw, applicability_context=(aircraft, version)))))
        self.reject_evidence(conflicting, selected, binding, "/observation_lineage/1/observation/applicability_context/0/value")

    def test_disposition_precedence_and_both_degraded_absence_flags(self) -> None:
        selected = measurement(unit=unit(), allowed_quality=("orphaned", "provider_degraded", "read_error", "unavailable"))
        other = source(resource_id="test.other")
        companion = CompanionSource(input_id="test.status", role=CompanionRole.STATUS, source=other)
        for condition in ("unavailable", "orphaned", "read_error"):
            bits = {condition: "accept_raw_only", "provider_degraded": "accept_without_value"}
            binding = compatible(selected, failure_policy=failure(**bits), companions=(companion,))
            primary = raw_absent(binding, condition, status="provider_degraded")
            normalized = Normalization(kind="absent", reason="normalization_not_attempted", input_id="binding.primary", condition=condition)
            sample = pinned_sample(
                selected, binding, observation_lineage=(inline(primary),), normalization=normalized, quality=tuple(sorted((condition, "provider_degraded")))
            )
            self.evaluate(sample, selected, binding)
            without_degraded = replace(sample, quality=(condition,))
            self.reject_evidence(without_degraded, selected, binding, "/quality")
            wrong_reason = replace(sample, normalization=replace(normalized, reason="input_unusable"))
            self.reject_evidence(wrong_reason, selected, binding, "/normalization/reason")
        binding = compatible(selected, failure_policy=failure(unavailable="accept_without_value"), companions=(companion,))
        primary = raw_absent(binding, "unavailable")
        late = observation(other, observation_id=uid(30), status="orphaned", value_evidence=RawValueEvidence(kind="absent", reason="orphaned"))
        normalized = Normalization(kind="absent", reason="input_unusable", input_id="binding.primary", condition="unavailable")
        sample = pinned_sample(selected, binding, observation_lineage=(inline(primary),), normalization=normalized, quality=("unavailable",))
        self.evaluate(sample, selected, binding)
        blocked = replace(sample, observation_lineage=(inline(primary), inline(late)), quality=("orphaned", "unavailable"))
        self.reject_evidence(blocked, selected, binding, "/observation_lineage/1/observation")

    def test_mismatched_direct_input_and_declared_transform(self) -> None:
        sample, selected, binding = array_mismatch()
        self.reject_evidence(sample, selected, binding, "/observation_lineage/0/observation")
        for sample, selected, binding in (array_mismatch(transformed=True), array_mismatch(disposition="accept_raw_only")):
            self.evaluate(sample, selected, binding)
        selected = measurement(allowed_quality=("provider_degraded", "type_mismatch"))
        binding = compatible(selected, failure_policy=failure(type_mismatch="accept_flagged", provider_degraded="accept_flagged"))
        raw = observation(binding.source, status="type_mismatch", diagnostic="Incorrect synthetic result")
        sample = pinned_sample(selected, binding, quality=("type_mismatch",), observation_lineage=(inline(raw),))
        self.reject_evidence(sample, selected, binding, "/observation_lineage/0/observation/status")
        raw = replace(raw, status="provider_degraded")
        self.evaluate(replace(sample, quality=("provider_degraded",), observation_lineage=(inline(raw),)), selected, binding)
        companion = CompanionSource(input_id="test.status", role=CompanionRole.STATUS, source=source(resource_id="test.status"))
        binding = replace(binding, companions=(companion,))
        wrong_type = observation(
            companion.source,
            observation_id=uid(30),
            observed_representation="boolean",
            value_evidence=RawValueEvidence(kind="inline", value=InlineValue(representation="boolean", value=True)),
        )
        sample = pinned_sample(selected, binding, quality=("type_mismatch",), observation_lineage=(inline(observation(binding.source)), inline(wrong_type)))
        self.evaluate(sample, selected, binding)
