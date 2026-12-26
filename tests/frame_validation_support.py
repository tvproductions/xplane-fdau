"""Catalog-backed evidence for frame validation."""

from dataclasses import replace
from typing import override
from unittest import TestCase

from xplane_fdau.acquisition import MeasurementFrame, MeasurementSample, RawObservation, validate_frame
from xplane_fdau.bindings import SourceBindingCatalog
from xplane_fdau.contracts import ContractValidationError
from xplane_fdau.measurements import MeasurementCatalog

from .binding_catalog_support import catalog as binding_catalog
from .binding_support import unit
from .measurement_catalog_support import catalog as measurement_catalog
from .measurement_frame_support import frame_args
from .sample_validation_support import observation, pinned_sample, record_pin
from .test_binding_catalog_validation import compatible, measurement
from .test_sample_lineage import referenced


def frame_case() -> tuple[MeasurementFrame, MeasurementCatalog, SourceBindingCatalog]:
    selected = measurement(unit=unit())
    binding = compatible(selected)
    raw = observation(binding.source)
    sample = pinned_sample(
        selected,
        binding,
        session_id=raw.session_id,
        stream_id=raw.stream_id,
        epoch_id=raw.epoch_id,
        observation_lineage=(referenced(raw),),
    )
    fields = frame_args()
    fields.pop("acquisition_utc")
    fields.pop("acquisition_anchor")
    fields.update(
        producer=raw.producer,
        session_id=raw.session_id,
        stream_id=raw.stream_id,
        epoch_id=raw.epoch_id,
        acquisition_clock=raw.timing.receipt_clock,
        acquisition_reading=raw.timing.receipt_reading,
        samples=(sample,),
        observations=(raw,),
    )
    measurements = measurement_catalog(definitions=(selected,))
    bindings = binding_catalog(definitions=(binding,))
    assert isinstance(measurements, MeasurementCatalog)
    assert isinstance(bindings, SourceBindingCatalog)
    return MeasurementFrame(**fields), measurements, bindings


def stale_observation(sample: MeasurementSample, raw: RawObservation) -> MeasurementSample:
    entry = referenced(raw)
    return replace(sample, observation_lineage=(replace(entry, observation_ref=replace(record_pin(raw), content_hash="0" * 64)),))


class FrameValidationCase(TestCase):
    @override
    def setUp(self) -> None:
        self.frame, self.measurements, self.bindings = frame_case()
        self.sample = self.frame.samples[0]
        self.raw = self.frame.observations[0]
        self.validate = validate_frame

    def reject(self, frame: MeasurementFrame, path: str, *, sample_index: int | None = None) -> None:
        with self.assertRaises(ContractValidationError) as caught:
            self.validate(frame, self.measurements, self.bindings)
        error = caught.exception
        identity = frame.frame_id if sample_index is None else frame.samples[sample_index].sample_id
        family = frame.contract_family if sample_index is None else frame.samples[sample_index].contract_family
        self.assertEqual((path, family, identity), (error.path, error.contract_family, error.identity))
        self.assertEqual(("<memory>", None, None), (error.source, error.line, error.column))
