"""Version-1 public interchange for acquisition records."""

from __future__ import annotations

from typing import BinaryIO

from ..contracts.canonical_json import _encode_document
from ..contracts.errors import ContractShapeError
from ._frame_io import _read_measurement_frame
from ._frame_wire import _measurement_frame_wire
from ._raw_io import _read_raw_observation
from ._raw_wire import _raw_observation_wire
from ._sample_io import _read_measurement_sample
from ._sample_wire import _measurement_sample_wire
from .models import MeasurementFrame, MeasurementSample, RawObservation

__all__ = [  # noqa: RUF022 -- canonical specification ownership order
    "load_raw_observation_v1",
    "loads_raw_observation_v1",
    "dump_raw_observation_v1",
    "dumps_raw_observation_v1",
    "load_measurement_sample_v1",
    "loads_measurement_sample_v1",
    "dump_measurement_sample_v1",
    "dumps_measurement_sample_v1",
    "load_measurement_frame_v1",
    "loads_measurement_frame_v1",
    "dump_measurement_frame_v1",
    "dumps_measurement_frame_v1",
]


def _read_binary(binary_file: BinaryIO) -> bytes:
    """Read one document from an open caller-owned binary stream."""
    if not callable(getattr(binary_file, "read", None)):
        raise TypeError("expected a binary stream")
    data = binary_file.read()
    if type(data) is not bytes:
        raise TypeError("expected a binary stream")
    return data


def load_raw_observation_v1(binary_file: BinaryIO, *, source: str = "<memory>") -> RawObservation:
    """Read one version-1 observation from a caller-owned binary stream."""
    return loads_raw_observation_v1(_read_binary(binary_file), source=source)


def loads_raw_observation_v1(data: str | bytes, *, source: str = "<memory>") -> RawObservation:
    """Read one observation from UTF-8 bytes or Unicode JSON text."""
    if type(data) not in (str, bytes):
        raise TypeError("raw observation input must be bytes or Unicode JSON text")
    return _read_raw_observation(data, source=source)


def dump_raw_observation_v1(value: RawObservation, binary_file: BinaryIO) -> None:
    """Write one canonical raw observation to a caller-owned stream."""
    if not callable(getattr(binary_file, "write", None)):
        raise TypeError("expected a binary stream")
    _write_binary(dumps_raw_observation_v1(value), binary_file)


def _write_binary(data: bytes, binary_file: BinaryIO) -> None:
    """Keep writing while a caller-owned stream makes bounded progress."""
    view = memoryview(data)
    offset = 0
    while offset < len(data):
        count = binary_file.write(view[offset:])
        if count is None or (type(count) is int and count == 0):
            raise BlockingIOError("binary stream made no write progress")
        if type(count) is not int or count < 0 or count > len(data) - offset:
            raise OSError("binary stream returned an invalid write count")
        offset += count


def dumps_raw_observation_v1(value: RawObservation) -> bytes:
    """Serialize an owned raw observation as canonical UTF-8 with its final LF."""
    if type(value) is not RawObservation:
        raise ContractShapeError("expected an owned raw observation", path="")
    return _encode_document(_raw_observation_wire(value))


def load_measurement_sample_v1(binary_file: BinaryIO, *, source: str = "<memory>") -> MeasurementSample:
    """Read one version-1 sample from a caller-owned binary stream."""
    return loads_measurement_sample_v1(_read_binary(binary_file), source=source)


def loads_measurement_sample_v1(data: str | bytes, *, source: str = "<memory>") -> MeasurementSample:
    """Read one measurement sample from JSON text or UTF-8 bytes."""
    if type(data) not in (str, bytes):
        raise TypeError("measurement sample input must be bytes or Unicode JSON text")
    return _read_measurement_sample(data, source=source)


def dump_measurement_sample_v1(value: MeasurementSample, binary_file: BinaryIO) -> None:
    """Write one canonical measurement sample to a caller-owned stream."""
    if not callable(getattr(binary_file, "write", None)):
        raise TypeError("expected a binary stream")
    _write_binary(dumps_measurement_sample_v1(value), binary_file)


def dumps_measurement_sample_v1(value: MeasurementSample) -> bytes:
    """Serialize one owned sample as canonical UTF-8 with its final LF."""
    if type(value) is not MeasurementSample:
        raise ContractShapeError("expected an owned measurement sample", path="")
    return _encode_document(_measurement_sample_wire(value))


def load_measurement_frame_v1(binary_file: BinaryIO, *, source: str = "<memory>") -> MeasurementFrame:
    """Read one version-1 frame from an open caller-owned binary stream."""
    return loads_measurement_frame_v1(_read_binary(binary_file), source=source)


def loads_measurement_frame_v1(data: str | bytes, *, source: str = "<memory>") -> MeasurementFrame:
    """Read one frame from JSON text or UTF-8 bytes."""
    if type(data) not in (str, bytes):
        raise TypeError("measurement frame input must be bytes or Unicode JSON text")
    return _read_measurement_frame(data, source=source)


def dump_measurement_frame_v1(value: MeasurementFrame, binary_file: BinaryIO) -> None:
    """Write a canonical frame to an open caller-owned binary stream."""
    if not callable(getattr(binary_file, "write", None)):
        raise TypeError("expected a binary stream")
    _write_binary(dumps_measurement_frame_v1(value), binary_file)


def dumps_measurement_frame_v1(value: MeasurementFrame) -> bytes:
    """Serialize an owned frame as canonical UTF-8 with its final LF."""
    if type(value) is not MeasurementFrame:
        raise ContractShapeError("expected an owned measurement frame", path="")
    return _encode_document(_measurement_frame_wire(value))
