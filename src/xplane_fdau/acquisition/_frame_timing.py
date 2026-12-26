"""Compare immutable receipt and acquisition instants without extrapolation."""

from datetime import date

from ..contracts._timing_validation import _utc_parts
from ..contracts.errors import ContractValidationError
from ..contracts.timing import ClockAnchor, compare_clock_readings
from .models import MeasurementFrame, RawObservation

_DAY_NS = 86_400_000_000_000
_UTC_LIMIT = date.max.toordinal() * _DAY_NS


def _interval(anchor: ClockAnchor, *, path: str) -> tuple[int, int]:
    """Convert both closed endpoints to exact nanoseconds since 0001-01-01."""
    year, month, day, hour, minute, second, ns = _utc_parts(anchor.utc.value)
    days = date(year, month, day).toordinal() - 1
    center = days * _DAY_NS + ((hour * 60 + minute) * 60 + second) * 1_000_000_000 + ns
    lower = center - anchor.uncertainty_ns
    upper = center + anchor.uncertainty_ns
    if lower < 0 or upper >= _UTC_LIMIT:
        raise ContractValidationError("clock interval exceeds the UTC calendar", path=path + "/uncertainty_ns")
    return lower, upper


def _validate_receipt(frame: MeasurementFrame, raw: RawObservation, index: int) -> None:
    """Require a receipt that can precede or coincide with acquisition."""
    timing = raw.timing
    path = f"/observations/{index}/timing"
    if timing.receipt_clock.clock_domain_id == frame.acquisition_clock.clock_domain_id:
        if timing.receipt_clock != frame.acquisition_clock:
            raise ContractValidationError("receipt and acquisition declare the same domain differently", path=path + "/receipt_clock")
        if compare_clock_readings(timing.receipt_reading, frame.acquisition_reading) > 0:
            raise ContractValidationError("receipt is later than acquisition", path=path + "/receipt_reading")
        return

    if not isinstance(frame.acquisition_anchor, ClockAnchor):
        raise ContractValidationError("cross-domain receipt requires an acquisition anchor", path="/acquisition_anchor")
    if not isinstance(timing.receipt_anchor, ClockAnchor):
        raise ContractValidationError("cross-domain receipt requires a receipt anchor", path=path + "/receipt_anchor")
    _, latest = _interval(frame.acquisition_anchor, path="/acquisition_anchor")
    earliest, _ = _interval(timing.receipt_anchor, path=path + "/receipt_anchor")
    if earliest > latest:
        raise ContractValidationError("receipt interval lies entirely after acquisition", path=path + "/receipt_utc")
