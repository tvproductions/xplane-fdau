"""Synthetic frame vectors with independently generated nested hashes."""

from __future__ import annotations

from hashlib import sha256
from typing import Any

from xplane_fdau.acquisition import loads_measurement_sample_v1, loads_raw_observation_v1
from xplane_fdau.contracts import ClockAnchor, ClockReading, UtcInstant

from .raw_observation_support import independent_bytes, raw_observation_wire, uid
from .test_measurement_sample_schema import sample_wire

FAMILY = "https://tvproductions.github.io/xplane-fdau/contracts/measurement-frame"
SCHEMA_NAME = "measurement-frame-v1.schema.json"


def sign(fields: dict[str, Any]) -> dict[str, Any]:
    body = {name: value for name, value in fields.items() if name != "content_hash"}
    fields["content_hash"] = sha256(independent_bytes(body)).hexdigest()
    return fields


def frame_wire() -> dict[str, Any]:
    observations = [sign(dict(raw_observation_wire(), observation_id=uid(number), sequence=sequence)) for number, sequence in ((11, 7), (10, 2))]
    samples = []
    for number, name, sequence, raw in zip((13, 12), ("test.a", "test.b"), (10, 1), observations, strict=True):
        sample = sample_wire()
        sample["measurement_ref"]["definition_id"] = name
        sample["observation_lineage"] = [
            {
                "kind": "reference",
                "observation_ref": {
                    "record_id": raw["observation_id"],
                    "contract_family": raw["contract_family"],
                    "schema_version": raw["schema_version"],
                    "content_hash": raw["content_hash"],
                },
            }
        ]
        samples.append(sign(dict(sample, sample_id=uid(number), sequence=sequence)))
    raw = observations[0]
    utc = "2026-11-22T00:00:00.123456789Z"
    reading = {"clock_domain_id": uid(6), "value": 12_000_000}
    return sign(
        {
            "contract_family": FAMILY,
            "schema_version": 1,
            "frame_id": uid(9),
            "producer": raw["producer"],
            "session_id": uid(3),
            "stream_id": uid(4),
            "epoch_id": uid(5),
            "sequence": 0,
            "acquisition_clock": raw["timing"]["receipt_clock"],
            "acquisition_reading": reading,
            "acquisition_utc": utc,
            "acquisition_anchor": {"monotonic_reading": reading.copy(), "utc": utc, "uncertainty_ns": 25},
            "samples": samples,
            "observations": observations,
            "limitations": ["z", "a"],
        }
    )


def frame_args() -> dict[str, Any]:
    fields = frame_wire()
    fields.pop("content_hash")
    fields["samples"] = [loads_measurement_sample_v1(independent_bytes(sample)) for sample in fields["samples"]]
    fields["observations"] = [loads_raw_observation_v1(independent_bytes(raw)) for raw in fields["observations"]]
    raw = fields["observations"][0]
    fields["producer"] = raw.producer
    fields["acquisition_clock"] = raw.timing.receipt_clock
    fields["acquisition_reading"] = ClockReading(**fields["acquisition_reading"])
    fields["acquisition_utc"] = UtcInstant(value=fields["acquisition_utc"])
    fields["acquisition_anchor"] = ClockAnchor(monotonic_reading=fields["acquisition_reading"], utc=fields["acquisition_utc"], uncertainty_ns=25)
    return fields
