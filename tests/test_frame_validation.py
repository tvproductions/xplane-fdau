"""Frame membership and recursive evidence validation."""

from dataclasses import replace
from typing import Any, cast

from xplane_fdau.acquisition import dumps_measurement_frame_v1
from xplane_fdau.contracts import ContractShapeError, ContractValidationError

from .binding_catalog_support import catalog
from .frame_validation_support import FrameValidationCase, stale_observation
from .raw_observation_support import uid
from .test_binding_catalog_validation import reference
from .test_sample_closure_validation import derived


class FrameValidationTests(FrameValidationCase):
    def test_frame_arguments(self) -> None:
        args = (self.frame, self.measurements, self.bindings)
        self.assertIsNone(self.validate(*args))
        self.assertIsNone(self.validate(replace(self.frame, samples=(), observations=()), *args[1:]))
        for ordinal, path in enumerate(("/frame", "/measurement_catalog", "/binding_catalog")):
            with self.subTest(path=path), self.assertRaises(ContractShapeError) as caught:
                self.validate(*cast(Any, (*args[:ordinal], *([()] * (3 - ordinal)))))
            self.assertEqual(
                (path, self.frame.contract_family, self.frame.frame_id if ordinal else None),
                (caught.exception.path, caught.exception.contract_family, caught.exception.identity),
            )

    def test_frame_unique_members(self) -> None:
        first = replace(self.sample, sample_id=uid(70))
        for second, path in ((replace(first, sample_id=uid(71)), "sequence"), (replace(first, sequence=1), "sample_id"), (first, "sample_id")):
            with self.subTest(path=path):
                self.reject(replace(self.frame, samples=(first, second)), "/samples/1/" + path)
        for other in (self.raw, replace(self.raw, sequence=1)):
            self.reject(replace(self.frame, observations=(self.raw, other)), "/observations/1/observation_id")

    def test_corroborating_bindings(self) -> None:
        a, b = (replace(self.bindings.definitions[0], definition_id=name) for name in ("test.a", "test.b"))
        pair = (replace(self.sample, binding_ref=reference(a), sample_id=uid(71)), replace(self.sample, binding_ref=reference(b), sample_id=uid(70)))
        self.assertIsNone(self.validate(replace(self.frame, samples=pair), self.measurements, catalog(definitions=(a, b))))
        with self.assertRaises(ContractValidationError) as caught:
            replace(self.frame, samples=pair[::-1])
        self.assertEqual("/samples/1", caught.exception.path)

    def test_frame_member_context(self) -> None:
        other = replace(self.raw, observation_id=uid(101))
        for field in ("session_id", "stream_id", "epoch_id"):
            self.reject(replace(self.frame, samples=(replace(self.sample, **{field: uid(99)}),)), f"/samples/0/{field}")
            self.reject(replace(self.frame, observations=(self.raw, replace(other, **{field: uid(99)}))), f"/observations/1/{field}")
        clock = replace(self.sample.evaluation_clock, resolution=100)
        reading = replace(self.sample.evaluation_reading, value=1)
        for field, value in (("evaluation_clock", clock), ("evaluation_reading", reading)):
            self.reject(replace(self.frame, samples=(replace(self.sample, **{field: value}),)), f"/samples/0/{field}")

    def test_unused_arrivals_and_independent_sequences(self) -> None:
        other = replace(self.raw, observation_id=uid(100), sequence=9)
        producer = replace(self.sample.producer, producer_instance_id=uid(101))
        sample = replace(self.sample, producer=producer, sequence=41)
        frame = replace(self.frame, samples=(sample,), observations=(other, self.raw), sequence=3)
        original = (frame.samples, frame.observations, dumps_measurement_frame_v1(frame))
        self.assertIsNone(self.validate(frame, self.measurements, self.bindings))
        self.assertEqual(original, (frame.samples, frame.observations, dumps_measurement_frame_v1(frame)))

    def test_frame_exact_pins(self) -> None:
        stale = stale_observation(self.sample, self.raw)
        binding = replace(self.sample.binding_ref, definition_hash="0" * 64)
        for sample, suffix in (
            (stale, "/observation_lineage/0/observation_ref/content_hash"),
            (replace(self.sample, binding_ref=binding), "/binding_ref/definition_hash"),
            (replace(self.sample, freshness_age_ns=1), "/freshness_age_ns"),
        ):
            self.reject(replace(self.frame, samples=(sample,)), "/samples/0" + suffix, sample_index=0)

    def test_frame_derived_parent(self) -> None:
        parent = replace(self.sample, sample_id=uid(71), sequence=1)
        child = derived(replace(self.sample, sample_id=uid(70), sequence=0), parent)
        frame = replace(self.frame, samples=(child, parent))
        self.assertIsNone(self.validate(frame, self.measurements, self.bindings))
        pin = "/samples/0/derivation/inputs/0/sample_ref"
        self.reject(replace(frame, samples=(child,)), pin, sample_index=0)
        self.reject(replace(frame, samples=(child, replace(parent, sequence=2))), pin + "/content_hash", sample_index=0)
        invalid = replace(parent, binding_ref=replace(parent.binding_ref, definition_hash="0" * 64))
        self.reject(replace(frame, samples=(derived(child, invalid), invalid)), "/samples/1/binding_ref/definition_hash", sample_index=1)

    def test_first_failure_follows_sample_order(self) -> None:
        parent = replace(self.sample, sample_id=uid(71), sequence=1)
        child = replace(self.sample, sample_id=uid(70), sequence=0)
        trouble = replace(parent, session_id=uid(90))
        other = replace(self.raw, observation_id=uid(91), epoch_id=uid(92))
        pin = "/samples/0/observation_lineage/0/observation_ref/content_hash"
        for target, arrivals, pointer in (
            (trouble, (self.raw,), "/samples/1/session_id"),
            (parent, (self.raw, other), "/observations/1/epoch_id"),
            (parent, (self.raw, self.raw), "/observations/1/observation_id"),
        ):
            valid = derived(child, target)
            frame = replace(self.frame, samples=(valid, target), observations=arrivals)
            self.reject(replace(frame, samples=(stale_observation(valid, self.raw), target)), pin, sample_index=0)
            self.reject(frame, pointer)
        later = stale_observation(parent, self.raw)
        self.reject(replace(self.frame, samples=(replace(child, session_id=uid(90)), later)), "/samples/0/session_id")
