"""Membership rules for an immutable measurement frame."""

from ..contracts.errors import ContractValidationError
from ..contracts.identity import DefinitionRef
from ._frame_timing import _validate_receipt
from .models import MeasurementFrame, MeasurementSample, RawObservation


def _frame_error(frame: MeasurementFrame, path: str, reason: str) -> ContractValidationError:
    return ContractValidationError(reason, path=path, contract_family=frame.contract_family, identity=frame.frame_id)


def _check_scope(frame: MeasurementFrame, member: MeasurementSample | RawObservation, path: str) -> None:
    for field in ("session_id", "stream_id", "epoch_id"):
        if getattr(member, field) != getattr(frame, field):
            raise _frame_error(frame, f"{path}/{field}", "record scope differs from the frame")


def _validate_frame_sample(
    frame: MeasurementFrame,
    sample: MeasurementSample,
    index: int,
    seen_ids: set[str],
    seen_keys: set[tuple[DefinitionRef, DefinitionRef, int]],
) -> None:
    path = f"/samples/{index}"
    if sample.sample_id in seen_ids:
        raise _frame_error(frame, path + "/sample_id", "duplicate sample UUID")
    seen_ids.add(sample.sample_id)
    _check_scope(frame, sample, path)
    key = (sample.measurement_ref, sample.binding_ref, sample.sequence)
    if key in seen_keys:
        raise _frame_error(frame, path + "/sequence", "duplicate sequence for this measurement and binding")
    seen_keys.add(key)
    if sample.evaluation_clock != frame.acquisition_clock:
        raise _frame_error(frame, path + "/evaluation_clock", "evaluation and acquisition clocks must match")
    if sample.evaluation_reading != frame.acquisition_reading:
        raise _frame_error(frame, path + "/evaluation_reading", "evaluation and acquisition readings must match")


def _validate_frame_observations(frame: MeasurementFrame) -> None:
    seen: set[str] = set()
    for index, raw in enumerate(frame.observations):
        path = f"/observations/{index}"
        if raw.observation_id in seen:
            raise _frame_error(frame, path + "/observation_id", "duplicate observation UUID")
        seen.add(raw.observation_id)
        _check_scope(frame, raw, path)
        try:
            _validate_receipt(frame, raw, index)
        except ContractValidationError as error:
            raise _frame_error(frame, error.path, str(error)) from error
