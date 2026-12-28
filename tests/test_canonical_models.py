"""Golden examples for the public canonical model inventory."""

from __future__ import annotations

import dataclasses
import json
import unittest
from typing import Any

from tests.binding_support import algorithm, payload, source, transform, transform_input
from tests.frame_validation_support import frame_case
from xplane_fdau import acquisition as acq
from xplane_fdau import bindings as bind
from xplane_fdau import canonical
from xplane_fdau import contracts as ct
from xplane_fdau import measurements as meas

from .test_canonical_operations import VECTORS, compact, documents, traps

# Index one reviewed catalog, record or nested value per structural class.
_GOLDEN: tuple[tuple[type[object], str, tuple[str | int, ...]], ...] = (
    (
        ct.DefinitionRef,
        "measurement_frame",
        (
            "samples",
            0,
            "measurement_ref",
        ),
    ),
    (
        ct.RecordRef,
        "measurement_frame",
        (
            "samples",
            0,
            "observation_lineage",
            0,
            "observation_ref",
        ),
    ),
    (
        ct.AlgorithmRef,
        "derived",
        (
            "derivation",
            "algorithm",
        ),
    ),
    (ct.Authority, "measurement_catalog", ("authority",)),
    (
        ct.ProvenanceSource,
        "measurement_catalog",
        (
            "provenance",
            0,
        ),
    ),
    (ct.ProducerIdentity, "measurement_frame", ("producer",)),
    (
        ct.ProviderIdentity,
        "measurement_frame",
        (
            "observations",
            0,
            "provider",
        ),
    ),
    (
        ct.AdapterIdentity,
        "measurement_frame",
        (
            "observations",
            0,
            "adapter",
        ),
    ),
    (
        ct.InlineValue,
        "measurement_frame",
        (
            "samples",
            0,
            "normalization",
            "value",
        ),
    ),
    (
        ct.RepresentationSpec,
        "measurement_catalog",
        (
            "definitions",
            0,
            "representation",
        ),
    ),
    (
        ct.ShapeSpec,
        "source_binding_catalog",
        (
            "definitions",
            0,
            "source",
            "declared_shape",
        ),
    ),
    (
        ct.UnitSpec,
        "measurement_catalog",
        (
            "definitions",
            0,
            "unit",
        ),
    ),
    (ct.ClockDomain, "measurement_frame", ("acquisition_clock",)),
    (ct.ClockReading, "measurement_frame", ("acquisition_reading",)),
    (ct.ClockAnchor, "measurement_frame", ("acquisition_anchor",)),
    (
        ct.UtcInstant,
        "measurement_frame",
        (
            "observations",
            0,
            "timing",
            "receipt_utc",
        ),
    ),
    (
        ct.ObservationTiming,
        "measurement_frame",
        (
            "observations",
            0,
            "timing",
        ),
    ),
    (
        meas.CoordinateSpec,
        "measurement_catalog",
        (
            "definitions",
            0,
            "coordinates",
        ),
    ),
    (
        meas.NumericSpec,
        "measurements",
        (
            "definitions",
            0,
            "numeric",
        ),
    ),
    (
        meas.FreshnessSpec,
        "measurement_catalog",
        (
            "definitions",
            0,
            "freshness",
        ),
    ),
    (
        meas.MeasurementDefinition,
        "measurement_catalog",
        (
            "definitions",
            0,
        ),
    ),
    (
        bind.FailurePolicy,
        "source_binding_catalog",
        (
            "definitions",
            0,
            "failure_policy",
        ),
    ),
    (
        bind.SourceSpec,
        "source_binding_catalog",
        (
            "definitions",
            0,
            "source",
        ),
    ),
    (
        bind.SourceBindingDefinition,
        "source_binding_catalog",
        (
            "definitions",
            0,
        ),
    ),
    (
        acq.RawValueEvidence,
        "measurement_frame",
        (
            "observations",
            0,
            "value_evidence",
        ),
    ),
    (
        acq.RawObservation,
        "measurement_frame",
        (
            "observations",
            0,
        ),
    ),
    (
        acq.ObservationLineage,
        "measurement_frame",
        (
            "samples",
            0,
            "observation_lineage",
            0,
        ),
    ),
    (
        acq.Normalization,
        "measurement_frame",
        (
            "samples",
            0,
            "normalization",
        ),
    ),
    (
        acq.DerivationInput,
        "derived",
        (
            "derivation",
            "inputs",
            0,
        ),
    ),
    (
        acq.Derivation,
        "measurement_frame",
        (
            "samples",
            0,
            "derivation",
        ),
    ),
    (
        acq.MeasurementSample,
        "measurement_frame",
        (
            "samples",
            0,
        ),
    ),
)


def additional_values() -> tuple[object, ...]:
    """Exercise variants omitted from the published positive documents."""
    frame, _, _ = frame_case()
    axis = meas.AxisSpec(axis_id="test.x", direction="x", sign_convention="positive")
    member = meas.EnumerationMember(code="test.active", label="Active", kind="known")
    extra = (
        ct.PayloadReference(media_type="application/octet-stream", byte_length=3, sha256="a" * 64, storage_role="test.raw", retention_status="retained"),
        payload(),
        ct.SourceTiming(clock=dataclasses.replace(frame.acquisition_clock, kind="source"), reading=frame.acquisition_reading, source_sequence=4),
        axis,
        member,
        meas.EnumerationSpec(members=[member]),
        meas.ApplicabilitySelector(class_id="test.aircraft", value="synthetic"),
        bind.BindingInputRef(input_id="test.primary", source=source(), required=True),
        bind.CompanionSource(input_id="test.companion", role=bind.CompanionRole.STATUS, source=source()),
        transform_input(),
        transform(),
        acq.AppliedTransform(step_id="test.step", algorithm=algorithm()),
    )
    return extra


def models() -> list[tuple[object, bytes]]:
    """Match each model to independently retained wire evidence."""
    cases: list[tuple[object, bytes]] = []
    for stem_name, reader in (
        ("measurement_frame", acq.loads_measurement_frame_v1),
        ("derived", acq.loads_measurement_sample_v1),
        ("measurement_catalog", meas.loads_measurement_catalog_v1),
        ("source_binding_catalog", bind.loads_source_binding_catalog_v1),
        ("measurements", meas.loads_measurement_catalog_v1),
        ("raw_observation", acq.loads_raw_observation_v1),
        ("measurement_sample", acq.loads_measurement_sample_v1),
    ):
        data = (VECTORS / f"{stem_name}.json").read_bytes()
        family: Any = reader(data)
        raw = json.loads(data)
        if stem_name in ["measurement_catalog", "source_binding_catalog", "raw_observation", "measurement_sample", "measurement_frame"]:
            cases.append((family, data))
        for expected, stem, route in _GOLDEN:
            if stem != stem_name or expected in (acq.RawObservation, acq.MeasurementSample):
                continue
            model = family
            wire = raw
            for item in route:
                model = model[item] if isinstance(item, int) else getattr(model, item)
                wire = wire[item]
            if type(model) is not expected:
                raise AssertionError(f"{stem_name} {route} no longer contains the pinned type")
            cases.append((model, compact(wire)))
    fragments = (
        '{"byte_length":3,"media_type":"application/octet-stream","retention_status":"retained","sha256":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","storage_role":"test.raw"}',
        '{"allowed_media_types":["application/octet-stream"],"allowed_storage_roles":["test.raw"]}',
        '{"clock":{"clock_domain_id":"00000000-0000-4000-8000-000000000006","kind":"source","origin":"test","producer_instance_id":"00000000-0000-4000-8000-000000000002","resolution":1,"scope":"test","unit":"nanosecond"},"reading":{"clock_domain_id":"00000000-0000-4000-8000-000000000006","value":0},"source_sequence":4}',
        '{"axis_id":"test.x","direction":"x","sign_convention":"positive"}',
        '{"code":"test.active","kind":"known","label":"Active"}',
        '{"members":[{"code":"test.active","kind":"known","label":"Active"}]}',
        '{"class_id":"test.aircraft","value":"synthetic"}',
        '{"input_id":"test.primary","required":true,"source":{"adapter":{"adapter_family_id":"test.adapter","adapter_version":"1"},"declared_representation":"real","declared_shape":{"kind":"scalar"},"native_unit":{"kind":"unit","quantity_id":"test.length","unit_id":"test.feet"},"provider":{"provider_family_id":"test.provider","provider_version":"1"},"resource_id":"test.primary","resource_kind":"test.resource"}}',
        '{"input_id":"test.companion","role":"status","source":{"adapter":{"adapter_family_id":"test.adapter","adapter_version":"1"},"declared_representation":"real","declared_shape":{"kind":"scalar"},"native_unit":{"kind":"unit","quantity_id":"test.length","unit_id":"test.feet"},"provider":{"provider_family_id":"test.provider","provider_version":"1"},"resource_id":"test.primary","resource_kind":"test.resource"}}',
        '{"input_id":"binding.primary","representation":"real","shape":{"kind":"scalar"},"unit":{"kind":"unit","quantity_id":"test.length","unit_id":"test.feet"}}',
        '{"algorithm":{"definition_hash":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","definition_id":"test.convert","definition_revision":1,"parameters":{}},"inputs":[{"input_id":"binding.primary","representation":"real","shape":{"kind":"scalar"},"unit":{"kind":"unit","quantity_id":"test.length","unit_id":"test.feet"}}],"output_representation":"real","output_shape":{"kind":"scalar"},"output_unit":{"kind":"unit","quantity_id":"test.length","unit_id":"test.feet"},"step_id":"test.convert"}',
        '{"algorithm":{"definition_hash":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa","definition_id":"test.convert","definition_revision":1,"parameters":{}},"step_id":"test.step"}',
    )
    cases.extend((value, (wire + "\n").encode()) for value, wire in zip(additional_values(), fragments, strict=True))
    return cases


class CanonicalModelTests(unittest.TestCase):
    def test_owned_structural_inventory(self) -> None:
        inventory = {getattr(group, name) for group in (ct, meas, bind, acq) for name in group.__all__ if dataclasses.is_dataclass(getattr(group, name))}
        examples = models()
        self.assertEqual(46, len(examples))
        self.assertCountEqual(inventory, [type(value) for value, _ in examples])
        for value, expected in examples:
            with self.subTest(model=type(value).__name__):
                self.assertEqual(expected, canonical.canonical_bytes(value))
                self.assertEqual(1, expected.count(b"\n"))

    def test_legacy_byte_paths(self) -> None:
        from xplane_fdau.contracts import canonical_json

        self.assertIs(ct.canonical_bytes, canonical_json.canonical_bytes)
        self.assertIsNot(ct.canonical_bytes, canonical.canonical_bytes)
        shared = [
            v
            for v, _ in models()
            if type(v)
            in (
                ct.ObservationTiming,
                ct.SourceTiming,
                ct.ClockDomain,
                ct.ClockReading,
                ct.ClockAnchor,
                ct.UtcInstant,
                ct.InlineValue,
                ct.PayloadReference,
                ct.PayloadSpec,
                ct.RepresentationSpec,
                ct.ShapeSpec,
                ct.UnitSpec,
            )
        ]
        self.assertEqual(12, len(shared))
        for model in [*shared, {}, {"test.value": [1, True, {}, 2.0]}]:
            self.assertEqual(ct.canonical_bytes(model), canonical.canonical_bytes(model))
        nested: object = {}
        for _ in range(33):
            nested = {"test.key": nested}
        for data in ({"bad": False}, {"test.text": "a\u030a"}, nested, {"test.key": [1, None]}):
            with self.assertRaises(ct.CanonicalJSONError) as narrow:
                ct.canonical_bytes(data)
            with self.assertRaises(ct.CanonicalJSONError) as wide:
                canonical.canonical_bytes(data)
            self.assertEqual(
                (type(narrow.exception), narrow.exception.path, str(narrow.exception)), (type(wide.exception), wide.exception.path, str(wide.exception))
            )
        value = documents()[0]
        with self.assertRaises(ct.CanonicalJSONError) as caught:
            ct.canonical_bytes(value)
        self.assertEqual(caught.exception.path, "")

    def test_excluded_root_types(self) -> None:
        for value in (*traps(), meas.ValidityState.VALID, "valid", 1, (1,), False, [1]):
            if type(value) is dict:
                continue
            with self.assertRaises(ct.CanonicalJSONError) as caught:
                canonical.canonical_bytes(value)
            self.assertEqual("", caught.exception.path)
