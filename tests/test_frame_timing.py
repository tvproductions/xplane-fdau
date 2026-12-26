"""Receipt order and exact clock correlations in a measurement frame."""

from dataclasses import replace

from xplane_fdau.acquisition import MeasurementFrame, RawObservation
from xplane_fdau.contracts import ClockAnchor, UtcInstant
from xplane_fdau.contracts._timing_validation import _OMITTED as _NO_ANCHOR
from xplane_fdau.contracts.values import _OMITTED

from .frame_validation_support import FrameValidationCase, stale_observation
from .raw_observation_support import uid
from .test_sample_lineage import referenced


class FrameTimingTests(FrameValidationCase):
    def accept(self, frame: MeasurementFrame) -> None:
        self.assertIsNone(self.validate(frame, self.measurements, self.bindings))

    def with_extra(self, raw: RawObservation) -> MeasurementFrame:
        return replace(self.frame, observations=(self.raw, replace(raw, observation_id=uid(55))))

    def test_receipt_order(self) -> None:
        reading = replace(self.frame.acquisition_reading, value=10)
        primary = replace(self.raw, timing=replace(self.raw.timing, receipt_reading=reading))
        sample = replace(self.sample, evaluation_reading=reading, observation_lineage=(referenced(primary),))
        frame = replace(self.frame, acquisition_reading=reading, observations=(primary,), samples=(sample,))
        for value in (9, 10, 11):
            raw = replace(self.raw, observation_id=uid(55), timing=replace(self.raw.timing, receipt_reading=replace(reading, value=value)))
            changed = replace(frame, observations=(primary, raw))
            if value <= 10:
                self.accept(changed)
            else:
                self.reject(changed, "/observations/1/timing/receipt_reading")
        changed_clock = replace(self.raw.timing.receipt_clock, resolution=2)
        self.reject(self.with_extra(replace(self.raw, timing=replace(self.raw.timing, receipt_clock=changed_clock))), "/observations/1/timing/receipt_clock")

    def test_stale_pin_precedes_late_arrival(self) -> None:
        timing = self.raw.timing
        late = replace(self.raw, timing=replace(timing, receipt_reading=replace(timing.receipt_reading, value=1)))
        frame = self.with_extra(late)
        broken = stale_observation(self.sample, self.raw)
        self.reject(replace(frame, samples=(broken,)), "/samples/0/observation_lineage/0/observation_ref/content_hash", sample_index=0)
        self.reject(frame, "/observations/1/timing/receipt_reading")

    def test_fractional_tick_reference_context(self) -> None:
        tick = replace(self.frame.acquisition_clock, unit="tick", tick_period={"numerator_ns": 1, "denominator": 3})
        reading = replace(self.frame.acquisition_reading, value=10)
        for value in (9, 7):
            receipt = replace(reading, value=value)
            raw = replace(self.raw, timing=replace(self.raw.timing, receipt_clock=tick, receipt_reading=receipt))
            frame = replace(self.frame, samples=(), observations=(raw,), acquisition_clock=tick, acquisition_reading=reading)
            self.accept(frame)
            sample = replace(
                self.sample,
                evaluation_clock=tick,
                evaluation_reading=reading,
                observation_lineage=(referenced(raw),),
                freshness_age_ns=_OMITTED if value == 9 else 1,
            )
            pinned = replace(frame, samples=(sample,))
            if value == 9:
                self.reject(pinned, "/samples/0/observation_lineage/0/observation_ref", sample_index=0)
            else:
                self.accept(pinned)

    def test_extreme_readings(self) -> None:
        low = replace(self.frame.acquisition_reading, value=-(2**63))
        high = replace(low, value=2**63 - 1)
        raw = replace(self.raw, timing=replace(self.raw.timing, receipt_reading=low))
        frame = replace(self.frame, samples=(), observations=(raw,), acquisition_reading=high)
        self.accept(frame)
        late = replace(self.raw, timing=replace(self.raw.timing, receipt_reading=high))
        self.reject(replace(frame, acquisition_reading=low, observations=(late,)), "/observations/0/timing/receipt_reading")

    def correlated(self, acquisition: str, receipt: str, acquisition_ns: int, receipt_ns: int) -> MeasurementFrame:
        raw = self.raw
        clock = replace(raw.timing.receipt_clock, clock_domain_id=uid(80))
        reading = replace(raw.timing.receipt_reading, clock_domain_id=uid(80), value=123)
        received = UtcInstant(value=receipt)
        arrival = ClockAnchor(monotonic_reading=reading, utc=received, uncertainty_ns=receipt_ns)
        timing = replace(raw.timing, receipt_clock=clock, receipt_reading=reading, receipt_utc=received, receipt_anchor=arrival)
        instant = UtcInstant(value=acquisition)
        anchor = ClockAnchor(monotonic_reading=self.frame.acquisition_reading, utc=instant, uncertainty_ns=acquisition_ns)
        return replace(
            self.frame, samples=(), observations=(raw, replace(raw, timing=timing, observation_id=uid(55))), acquisition_utc=instant, acquisition_anchor=anchor
        )

    def test_foreign_receipt_requires_anchors(self) -> None:
        now = self.raw.timing.receipt_utc.value
        frame = self.correlated(now, now, 0, 0)
        raw = frame.observations[1]
        self.accept(frame)
        self.reject(replace(frame, acquisition_anchor=_OMITTED, acquisition_utc=_OMITTED), "/acquisition_anchor")
        missing = replace(raw, timing=replace(raw.timing, receipt_anchor=_NO_ANCHOR))
        self.reject(replace(frame, observations=(self.raw, missing)), "/observations/1/timing/receipt_anchor")
        producer = replace(raw.producer, producer_instance_id=uid(88))
        clock = replace(raw.timing.receipt_clock, producer_instance_id=uid(88))
        other = replace(raw, producer=producer, timing=replace(raw.timing, receipt_clock=clock))
        self.accept(replace(frame, observations=(self.raw, other)))
        sample = replace(self.sample, observation_lineage=(referenced(other),), freshness_age_ns=_OMITTED)
        linked = replace(frame, observations=(other,), samples=(sample,))
        self.accept(linked)
        self.reject(replace(linked, samples=(replace(sample, freshness_age_ns=0),)), "/samples/0/freshness_age_ns", sample_index=0)

    def test_utc_interval_boundaries(self) -> None:
        acquisition = "2400-02-29T23:59:59.999999998Z"
        for receipt in (acquisition, "2400-02-28T20:00:00.000000000Z", "2400-03-01T00:00:00.000000001Z"):
            self.accept(self.correlated(acquisition, receipt, 1, 2))
        self.reject(self.correlated(acquisition, "2400-03-01T00:00:00.000000002Z", 1, 2), "/observations/1/timing/receipt_utc")
        for endpoint in ("0001-01-01T00:00:00.000000000Z", "9999-12-31T23:59:59.999999999Z"):
            with self.subTest(endpoint=endpoint):
                self.accept(self.correlated(endpoint, endpoint, 0, 0))
                self.reject(self.correlated(endpoint, endpoint, 1, 0), "/acquisition_anchor/uncertainty_ns")
                self.reject(self.correlated(endpoint, endpoint, 0, 1), "/observations/1/timing/receipt_anchor/uncertainty_ns")
