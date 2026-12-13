"""Record-local measurement frame contract tests."""

from __future__ import annotations

import unittest
from dataclasses import FrozenInstanceError, replace
from typing import Any, cast

from xplane_fdau.acquisition import MeasurementFrame, ObservationLineage
from xplane_fdau.contracts import CanonicalJSONError, ClockReading, ContractShapeError, ContractValidationError, UtcInstant
from xplane_fdau.contracts.values import _OMITTED

from .measurement_frame_support import FAMILY, frame_args, frame_wire
from .raw_observation_support import uid


class MeasurementFrameTests(unittest.TestCase):
    def test_frame_freezes_sequences_and_keeps_empty_distinct_from_omitted(self) -> None:
        args = frame_args()
        frame = MeasurementFrame(**args)
        for name in ("samples", "observations", "limitations"):
            self.assertIsInstance(getattr(frame, name), tuple)
            args[name].clear()
        self.assertEqual((2, 2, ("z", "a")), (len(frame.samples), len(frame.observations), frame.limitations))
        self.assertEqual(frame_wire()["content_hash"], frame.content_hash)
        self.assertFalse(hasattr(frame, "__dict__"))
        field = "sequence"
        with self.assertRaises(FrozenInstanceError):
            setattr(frame, field, 2)
        with self.assertRaises(TypeError):
            MeasurementFrame(**cast(dict[str, Any], dict(args, content_hash="0" * 64)))
        empty = replace(frame, samples=[], observations=[], limitations=[], acquisition_utc=_OMITTED, acquisition_anchor=_OMITTED)
        self.assertEqual(((), (), ()), (empty.samples, empty.observations, empty.limitations))
        self.assertNotEqual(empty.content_hash, replace(empty, limitations=_OMITTED).content_hash)

    def test_sequence_and_member_shapes(self) -> None:
        frame = MeasurementFrame(**frame_args())
        self.assertEqual(0, frame.sequence)
        self.assertEqual(2**63 - 1, replace(frame, sequence=2**63 - 1).sequence)
        for sequence, expected in ((True, ContractShapeError), (-1, ContractValidationError), (2**63, CanonicalJSONError)):
            with self.subTest(sequence=sequence), self.assertRaises(expected) as raised:
                replace(frame, sequence=sequence)
            self.assertEqual("/sequence", raised.exception.path)
        for name, value, path in (
            ("samples", [frame.observations[0]], "/samples/0"),
            ("observations", [frame.samples[0]], "/observations/0"),
            ("samples", [frame.samples[0]] * 65536, "/samples"),
            ("observations", [frame.observations[0]] * 65536, "/observations"),
            ("limitations", ["x"] * 257, "/limitations"),
        ):
            with self.subTest(name=name, path=path), self.assertRaises(ContractShapeError) as raised:
                replace(frame, **{name: value})
            self.assertEqual(path, raised.exception.path)
        with self.assertRaises(ContractValidationError) as raised:
            replace(frame, limitations=["z", "z"])
        self.assertEqual("/limitations/1", raised.exception.path)

    def test_frame_clock_and_anchor_require_one_instant(self) -> None:
        frame = MeasurementFrame(**frame_args())
        args = frame_args()
        for changes, path in (
            ({"acquisition_clock": replace(frame.acquisition_clock, kind="source")}, "/acquisition_clock/kind"),
            (
                {"acquisition_clock": replace(frame.acquisition_clock, producer_instance_id=uid(20))},
                "/acquisition_clock/producer_instance_id",
            ),
            ({"acquisition_reading": replace(frame.acquisition_reading, clock_domain_id=uid(20))}, "/acquisition_reading/clock_domain_id"),
            (
                {"acquisition_anchor": replace(args["acquisition_anchor"], monotonic_reading=ClockReading(clock_domain_id=uid(6), value=0))},
                "/acquisition_anchor/monotonic_reading",
            ),
            (
                {"acquisition_anchor": replace(args["acquisition_anchor"], utc=UtcInstant(value="2026-11-22T00:00:00.123456788Z"))},
                "/acquisition_anchor/utc",
            ),
            ({"acquisition_anchor": _OMITTED}, "/acquisition_anchor"),
            ({"acquisition_utc": _OMITTED}, "/acquisition_utc"),
        ):
            with self.subTest(path=path), self.assertRaises(ContractValidationError) as raised:
                replace(frame, **changes)
            self.assertEqual((path, FAMILY, uid(9)), (raised.exception.path, raised.exception.contract_family, raised.exception.identity))

    def test_frame_preserves_arrival_and_checks_sample_order(self) -> None:
        frame = MeasurementFrame(**frame_args())
        first, second = frame.samples
        self.assertEqual((uid(11), uid(10)), tuple(raw.observation_id for raw in frame.observations))
        self.assertEqual((7, 2), tuple(raw.sequence for raw in frame.observations))
        self.assertEqual((uid(13), uid(12)), tuple(sample.sample_id for sample in frame.samples))
        matching = replace(second, measurement_ref=first.measurement_ref, binding_ref=first.binding_ref, sequence=first.sequence)
        for pair in (
            (second, first),
            (replace(first, measurement_ref=replace(first.measurement_ref, definition_revision=2)), matching),
            (replace(first, binding_ref=replace(first.binding_ref, definition_id="test.z")), matching),
            (replace(first, binding_ref=replace(first.binding_ref, definition_revision=2)), matching),
            (replace(first, sequence=11), matching),
            (first, matching),
        ):
            with self.subTest(pair=tuple(sample.sample_id for sample in pair)), self.assertRaises(ContractValidationError) as raised:
                replace(frame, samples=pair)
            self.assertEqual("/samples/1", raised.exception.path)
        corroborating = replace(matching, binding_ref=replace(matching.binding_ref, definition_id="test.z"), sequence=0)
        self.assertEqual((first, corroborating), replace(frame, samples=[first, corroborating]).samples)

    def test_frame_sample_lineage_requires_an_embedded_observation_id(self) -> None:
        frame = MeasurementFrame(**frame_args())
        first = frame.samples[0]
        inline = replace(first, observation_lineage=[ObservationLineage(kind="inline", observation=frame.observations[0])])
        for fields, pointer in (
            ({"samples": [inline]}, "/samples/0/observation_lineage/0/kind"),
            ({"observations": [frame.observations[1]]}, "/samples/0/observation_lineage/0/observation_ref/record_id"),
        ):
            with self.subTest(pointer=pointer), self.assertRaises(ContractValidationError) as raised:
                replace(frame, **cast(dict[str, Any], fields))
            self.assertEqual((pointer, FAMILY, uid(9)), (raised.exception.path, raised.exception.contract_family, raised.exception.identity))
        self.assertEqual(tuple(frame.observations), replace(frame, samples=[first]).observations)
