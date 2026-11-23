"""Record-local checks for immutable measurement samples."""

from __future__ import annotations

import unittest
from dataclasses import FrozenInstanceError, replace
from typing import Any, cast

from xplane_fdau.acquisition import (
    AppliedTransform,
    Derivation,
    DerivationInput,
    MeasurementSample,
    Normalization,
    ObservationLineage,
    loads_raw_observation_v1,
)
from xplane_fdau.contracts import (
    AlgorithmRef,
    CanonicalJSONError,
    ClockDomain,
    ClockReading,
    ContractShapeError,
    ContractValidationError,
    DefinitionRef,
    InlineValue,
    PayloadReference,
    ProducerIdentity,
    RecordRef,
    UnitSpec,
)

from .raw_observation_support import FAMILY as RAW_FAMILY
from .raw_observation_support import independent_bytes, raw_observation_wire, uid
from .test_measurement_sample_schema import ALGORITHM, FAMILY, PAYLOAD, UNIT


def sample_args() -> dict[str, Any]:
    raw = loads_raw_observation_v1(independent_bytes(raw_observation_wire()))
    return {
        "contract_family": FAMILY,
        "schema_version": 1,
        "sample_id": uid(8),
        "producer": ProducerIdentity(implementation_id="test.sample", implementation_version="1", producer_instance_id=uid(99)),
        "session_id": uid(3),
        "stream_id": uid(4),
        "epoch_id": uid(5),
        "sequence": 0,
        "measurement_ref": DefinitionRef(definition_id="test.measurement", definition_revision=1, definition_hash="a" * 64),
        "binding_ref": DefinitionRef(definition_id="test.binding", definition_revision=1, definition_hash="b" * 64),
        "evaluation_clock": raw.timing.receipt_clock,
        "evaluation_reading": ClockReading(clock_domain_id=uid(6), value=12_000_000),
        "normalization": Normalization(kind="succeeded", value=InlineValue(representation="real", value=1.0), unit=UnitSpec(**UNIT)),
        "applied_transforms": [],
        "validity": "valid",
        "quality": [],
        "observation_lineage": [ObservationLineage(kind="inline", observation=raw)],
        "derivation": Derivation(kind="direct"),
    }


def record_ref(family: str, number: int, digest: str = "f" * 64) -> RecordRef:
    return RecordRef(record_id=uid(number), contract_family=family, schema_version=1, content_hash=digest)


class MeasurementSampleTests(unittest.TestCase):
    def test_sample_identity_and_immutable_fields(self) -> None:
        args = sample_args()
        original = MeasurementSample(**args)
        digest = original.content_hash
        for field in ("sample_id", "session_id", "stream_id", "epoch_id"):
            with self.subTest(field=field), self.assertRaises(ContractValidationError) as raised:
                MeasurementSample(**cast(dict[str, Any], dict(args, **{field: "invalid"})))
            self.assertEqual(f"/{field}", raised.exception.path)
        self.assertEqual(0, original.sequence)
        self.assertEqual((1 << 63) - 1, replace(original, sequence=(1 << 63) - 1).sequence)
        with self.assertRaises(ContractShapeError) as raised:
            MeasurementSample(**cast(dict[str, Any], dict(args, sequence=True)))
        self.assertEqual("/sequence", raised.exception.path)
        for field, expected in (("measurement_ref", "a"), ("binding_ref", "b")):
            ref = getattr(original, field)
            self.assertEqual((f"test.{field.removesuffix('_ref')}", 1, expected * 64), (ref.definition_id, ref.definition_revision, ref.definition_hash))
            with self.assertRaises(ContractShapeError) as raised:
                MeasurementSample(**cast(dict[str, Any], dict(args, **{field: record_ref(RAW_FAMILY, 1)})))
            self.assertEqual(f"/{field}", raised.exception.path)
        self.assertFalse(hasattr(original, "__dict__"))
        field = "sequence"
        with self.assertRaises(FrozenInstanceError):
            setattr(original, field, 2)
        with self.assertRaises(TypeError):
            MeasurementSample(**cast(dict[str, Any], dict(args, content_hash="0" * 64)))
        for name in ("applied_transforms", "quality", "observation_lineage"):
            self.assertIsInstance(getattr(original, name), tuple)
            args[name].clear()
        self.assertEqual(1, len(original.observation_lineage))
        self.assertEqual(digest, original.content_hash)

    def test_normalization_and_quality_matrix(self) -> None:
        base = MeasurementSample(**sample_args())
        absent = Normalization(kind="absent", reason="input_unusable", input_id="test.input", condition="unavailable")
        failed = Normalization(kind="absent", reason="normalization_failed", failed_step_id="test.step")
        for quality, normalization, compatible in (
            ("conversion_failed", failed, ("invalid", "unknown")),
            ("dropped", absent, ("invalid", "unknown")),
            *((flag, absent, ("invalid", "unknown")) for flag in ("orphaned", "read_error", "unavailable")),
            *((flag, base.normalization, ("invalid", "unknown")) for flag in ("out_of_declared_range", "stale", "type_mismatch")),
            *(
                (flag, base.normalization, ("valid", "invalid", "unknown"))
                for flag in ("discontinuous", "duplicate", "precision_lost", "provider_degraded", "reordered", "rounded", "saturated")
            ),
        ):
            for validity in ("valid", "invalid", "unknown", "not_applicable"):
                with self.subTest(quality=quality, validity=validity):
                    if validity in compatible:
                        value = replace(base, quality=[quality], validity=validity, normalization=normalization)
                        self.assertEqual((quality,), value.quality)
                        self.assertEqual(normalization, value.normalization)
                    else:
                        with self.assertRaises(ContractValidationError):
                            replace(base, quality=[quality], validity=validity, normalization=normalization)
        for quality in (("out_of_declared_range",), ("saturated",), ()):
            with self.assertRaises(ContractValidationError):
                replace(base, normalization=absent, validity="unknown", quality=quality)
        not_applicable = Normalization(kind="absent", reason="not_applicable")
        replace(base, normalization=not_applicable, validity="not_applicable")
        with self.assertRaises(ContractValidationError):
            replace(base, normalization=not_applicable, validity="unknown")
        for flag in ("conversion_failed", "dropped", "orphaned", "read_error", "unavailable"):
            with self.subTest(flag=flag), self.assertRaises(ContractValidationError):
                replace(base, validity="invalid", quality=[flag])
        for flags in (("rounded", "rounded"), ("stale", "rounded")):
            with self.assertRaises(ContractValidationError) as raised:
                replace(base, validity="unknown", quality=flags)
            self.assertEqual("/quality/1", raised.exception.path)

    def test_failed_step_and_derived_value(self) -> None:
        base = MeasurementSample(**sample_args())
        failed = Normalization(kind="absent", reason="normalization_failed", failed_step_id="test.failed")
        with self.assertRaises(ContractShapeError) as raised:
            Normalization(kind="absent", reason="normalization_failed")
        self.assertEqual("/failed_step_id", raised.exception.path)
        for extra in ({"value": InlineValue(representation="integer", value=0)}, {"payload": PayloadReference(**cast(Any, PAYLOAD))}):
            with self.assertRaises(ContractShapeError):
                Normalization(**cast(dict[str, Any], {"kind": "absent", "reason": "not_applicable"} | extra))
        with self.assertRaises((ContractShapeError, ContractValidationError)) as raised:
            Normalization(kind="succeeded", payload=PayloadReference(**cast(Any, PAYLOAD)), unit=UnitSpec(**UNIT))
        self.assertEqual("/unit/kind", raised.exception.path)
        with self.assertRaises(ContractValidationError):
            replace(base, normalization=failed, validity="invalid", quality=["rounded"])
        algo = AlgorithmRef(**cast(dict[str, Any], ALGORITHM))
        transforms = [AppliedTransform(step_id=step, algorithm=algo) for step in ("test.z", "test.a")]
        flags = ["conversion_failed", "precision_lost", "rounded"]
        value = replace(base, normalization=failed, validity="unknown", quality=flags, applied_transforms=transforms)
        self.assertEqual(("test.z", "test.a"), tuple(item.step_id for item in value.applied_transforms))
        with self.assertRaises(ContractValidationError):
            replace(value, applied_transforms=[AppliedTransform(step_id="test.failed", algorithm=algo)])
        absent = Normalization(kind="absent", reason="normalization_not_attempted", input_id="test.input", condition="read_error")
        with self.assertRaises(ContractValidationError):
            replace(value, normalization=absent, quality=["read_error"])
        item = DerivationInput(input_id="test.parent", sample_ref=record_ref(FAMILY, 15))
        algorithm = Derivation(kind="algorithm", algorithm=algo, inputs=[item])
        replace(base, derivation=algorithm)
        with self.assertRaises(ContractValidationError):
            replace(value, derivation=algorithm)
        with self.assertRaises(ContractShapeError):
            Derivation(kind="direct", algorithm=algo, inputs=[item])

    def test_evaluation_clock_and_optional_age(self) -> None:
        base = MeasurementSample(**sample_args())
        self.assertNotEqual(base.content_hash, replace(base, freshness_age_ns=0).content_hash)
        self.assertEqual(0, replace(base, freshness_age_ns=0).freshness_age_ns)
        self.assertEqual((1 << 63) - 1, replace(base, freshness_age_ns=(1 << 63) - 1).freshness_age_ns)
        for age, error in ((True, ContractShapeError), (-1, ContractValidationError), (1 << 63, CanonicalJSONError)):
            with self.subTest(age=age), self.assertRaises(error) as raised:
                replace(base, freshness_age_ns=age)
            self.assertEqual("/freshness_age_ns", raised.exception.path)
        for field, value, path in (
            ("evaluation_clock", replace(base.evaluation_clock, kind="source"), "/evaluation_clock/kind"),
            ("evaluation_reading", ClockReading(clock_domain_id=uid(7), value=0), "/evaluation_reading/clock_domain_id"),
        ):
            with self.subTest(field=field), self.assertRaises((ContractShapeError, ContractValidationError)) as raised:
                replace(base, **{field: value})
            self.assertEqual(path, raised.exception.path)
        self.assertIs(type(base.evaluation_clock), ClockDomain)

    def test_lineage_order_reference_kinds_and_identity(self) -> None:
        base = MeasurementSample(**sample_args())
        observation_refs = [ObservationLineage(kind="reference", observation_ref=record_ref(RAW_FAMILY, number)) for number in (20, 10)]
        self.assertEqual(tuple(observation_refs), replace(base, observation_lineage=observation_refs).observation_lineage)
        with self.assertRaises(ContractValidationError) as raised:
            duplicate = ObservationLineage(kind="reference", observation_ref=record_ref(RAW_FAMILY, 1))
            replace(base, observation_lineage=[*base.observation_lineage, duplicate])
        self.assertEqual("/observation_lineage/1/observation_ref/record_id", raised.exception.path)
        with self.assertRaises((ContractShapeError, ContractValidationError)) as raised:
            ObservationLineage(kind="reference", observation_ref=record_ref(FAMILY, 1))
        self.assertEqual("/observation_ref/contract_family", raised.exception.path)
        with self.assertRaises(ContractShapeError):
            replace(base, observation_lineage=[])
        algo = AlgorithmRef(**cast(dict[str, Any], ALGORITHM))
        item_z = DerivationInput(input_id="test.z", sample_ref=record_ref(FAMILY, 20))
        item_a = DerivationInput(input_id="test.a", sample_ref=record_ref(FAMILY, 10))
        parent = Derivation(kind="algorithm", algorithm=algo, inputs=[item_z, item_a])
        self.assertEqual((item_z, item_a), replace(base, derivation=parent).derivation.inputs)
        for second, leaf in (
            (replace(item_a, input_id="test.z"), "input_id"),
            (replace(item_a, sample_ref=item_z.sample_ref), "sample_ref"),
            (replace(item_a, sample_ref=record_ref(FAMILY, 8)), "sample_ref/record_id"),
        ):
            with self.subTest(leaf=leaf), self.assertRaises(ContractValidationError) as raised:
                replace(base, derivation=replace(parent, inputs=[item_z, second]))
            self.assertTrue(raised.exception.path.endswith("/inputs/1/" + leaf))
        replace(base, derivation=replace(parent, inputs=[item_z, replace(item_a, sample_ref=record_ref(FAMILY, 20, "a" * 64))]))
