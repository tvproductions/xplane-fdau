"""Immutable version-1 acquisition evidence records."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType

from ..bindings.models import FailureCondition
from ..contracts._content_hash import _record_content_hash
from ..contracts.identity import AlgorithmRef, DefinitionRef, RecordRef
from ..contracts.provenance import AdapterIdentity, ProducerIdentity, ProviderIdentity
from ..contracts.timing import ClockAnchor, ClockDomain, ClockReading, ObservationTiming, UtcInstant
from ..contracts.values import _OMITTED, InlineValue, PayloadReference, ScalarRepresentation, UnitSpec, ValueRepresentation, _Missing
from ..measurements.models import ApplicabilitySelector, QualityFlag, ValidityState

__all__ = [  # noqa: RUF022 -- canonical specification ownership order
    "RawAbsentReason",
    "ObservationStatus",
    "NormalizedAbsentReason",
    "RawValueEvidence",
    "RawObservation",
    "AppliedTransform",
    "ObservationLineage",
    "Normalization",
    "DerivationInput",
    "Derivation",
    "MeasurementSample",
    "MeasurementFrame",
]


class RawAbsentReason(StrEnum):
    """The underlying condition that prevented a raw value."""

    UNAVAILABLE = "unavailable"
    ORPHANED = "orphaned"
    READ_ERROR = "read_error"


class ObservationStatus(StrEnum):
    """The adapter status on one raw observation."""

    OK = "ok"
    UNAVAILABLE = "unavailable"
    ORPHANED = "orphaned"
    TYPE_MISMATCH = "type_mismatch"
    READ_ERROR = "read_error"
    PROVIDER_DEGRADED = "provider_degraded"


class NormalizedAbsentReason(StrEnum):
    """Reason that evaluation produced no normalized value."""

    INPUT_UNUSABLE = "input_unusable"
    NORMALIZATION_NOT_ATTEMPTED = "normalization_not_attempted"
    NORMALIZATION_FAILED = "normalization_failed"
    NOT_APPLICABLE = "not_applicable"


@dataclass(frozen=True, slots=True, kw_only=True)
class RawValueEvidence:
    """An inline observation, byte reference, or explicit absence."""

    kind: str
    value: InlineValue | _Missing = _OMITTED
    payload: PayloadReference | _Missing = _OMITTED
    reason: RawAbsentReason | str | _Missing = _OMITTED

    def __post_init__(self) -> None:
        from ._raw_validation import _validate_evidence_fields
        from ._raw_wire import _raw_evidence_wire

        fields = _raw_evidence_wire(self)
        for phase in range(3):
            _validate_evidence_fields(fields, phase, path="")
        if isinstance(self.reason, str):
            object.__setattr__(self, "reason", RawAbsentReason(self.reason))


@dataclass(frozen=True, slots=True, kw_only=True)
class RawObservation:
    """The raw evidence and context supplied by an external adapter."""

    contract_family: str
    schema_version: int
    observation_id: str
    producer: ProducerIdentity
    provider: ProviderIdentity
    adapter: AdapterIdentity
    session_id: str
    stream_id: str
    epoch_id: str
    sequence: int
    connection_generation: int
    source_generation: int
    resource_kind: str
    resource_id: str
    observed_shape: Sequence[int]
    observed_representation: ValueRepresentation | str
    value_evidence: RawValueEvidence
    timing: ObservationTiming
    applicability_context: Sequence[ApplicabilitySelector]
    status: ObservationStatus | str
    limitations: Sequence[str]
    resource_selection: Mapping[str, object] | _Missing = _OMITTED
    observed_element_representation: ScalarRepresentation | str | _Missing = _OMITTED
    diagnostic: str | _Missing = _OMITTED
    _content_hash: str = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        from ._raw_validation import _validate_raw_fields
        from ._raw_wire import _raw_observation_wire

        for name in ("observed_shape", "applicability_context", "limitations"):
            value = getattr(self, name)
            if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray, memoryview)):
                object.__setattr__(self, name, tuple(value))
        selection = self.resource_selection
        if isinstance(selection, Mapping):
            object.__setattr__(self, "resource_selection", MappingProxyType(dict(selection)))
        fields = _raw_observation_wire(self, include_hash=False)
        for phase in range(3):
            _validate_raw_fields(fields, phase)
        object.__setattr__(self, "observed_representation", ValueRepresentation(self.observed_representation))
        if isinstance(self.observed_element_representation, str):
            object.__setattr__(self, "observed_element_representation", ScalarRepresentation(self.observed_element_representation))
        object.__setattr__(self, "status", ObservationStatus(self.status))
        object.__setattr__(self, "_content_hash", _record_content_hash(fields))

    @property
    def content_hash(self) -> str:
        """Return the record's canonical SHA-256 identity."""
        return self._content_hash


@dataclass(frozen=True, slots=True, kw_only=True)
class AppliedTransform:
    """Pin one completed transform step and its algorithm."""

    step_id: str
    algorithm: AlgorithmRef

    def __post_init__(self) -> None:
        from ._sample_validation import _validate_applied_transform_fields
        from ._sample_wire import _applied_transform_wire

        fields = _applied_transform_wire(self)
        for phase in range(3):
            _validate_applied_transform_fields(fields, phase, path="")


@dataclass(frozen=True, slots=True, kw_only=True)
class ObservationLineage:
    """Retain an inline raw observation or an exact reference to it."""

    kind: str
    observation: RawObservation | _Missing = _OMITTED
    observation_ref: RecordRef | _Missing = _OMITTED

    def __post_init__(self) -> None:
        from ._sample_validation import _validate_lineage_fields
        from ._sample_wire import _lineage_wire

        fields = _lineage_wire(self)
        for phase in range(3):
            _validate_lineage_fields(fields, phase, path="")


@dataclass(frozen=True, slots=True, kw_only=True)
class Normalization:
    """Keep the succeeded output and unit or the reason no output exists."""

    kind: str
    value: InlineValue | _Missing = _OMITTED
    payload: PayloadReference | _Missing = _OMITTED
    unit: UnitSpec | _Missing = _OMITTED
    reason: NormalizedAbsentReason | str | _Missing = _OMITTED
    input_id: str | _Missing = _OMITTED
    condition: FailureCondition | str | _Missing = _OMITTED
    failed_step_id: str | _Missing = _OMITTED

    def __post_init__(self) -> None:
        from ._sample_validation import _validate_normalization_fields
        from ._sample_wire import _normalization_wire

        fields = _normalization_wire(self)
        for phase in range(3):
            _validate_normalization_fields(fields, phase, path="")
        if isinstance(self.reason, str):
            object.__setattr__(self, "reason", NormalizedAbsentReason(self.reason))
        if isinstance(self.condition, str):
            object.__setattr__(self, "condition", FailureCondition(self.condition))


@dataclass(frozen=True, slots=True, kw_only=True)
class DerivationInput:
    """Name and pin one parent sample influencing the output."""

    input_id: str
    sample_ref: RecordRef

    def __post_init__(self) -> None:
        from ._sample_validation import _validate_derivation_input_fields
        from ._sample_wire import _derivation_input_wire

        fields = _derivation_input_wire(self)
        for phase in range(3):
            _validate_derivation_input_fields(fields, phase, path="")


@dataclass(frozen=True, slots=True, kw_only=True)
class Derivation:
    """Declare direct evidence or ordered inputs to a named algorithm."""

    kind: str
    algorithm: AlgorithmRef | _Missing = _OMITTED
    inputs: Sequence[DerivationInput] | _Missing = _OMITTED

    def __post_init__(self) -> None:
        from ._sample_validation import _validate_derivation_fields
        from ._sample_wire import _derivation_wire

        if isinstance(self.inputs, Sequence) and not isinstance(self.inputs, (str, bytes, bytearray, memoryview)):
            object.__setattr__(self, "inputs", tuple(self.inputs))
        fields = _derivation_wire(self)
        for phase in range(3):
            _validate_derivation_fields(fields, phase, path="")


@dataclass(frozen=True, slots=True, kw_only=True)
class MeasurementSample:
    """Preserve normalized measurement evidence and its ordered lineage."""

    contract_family: str
    schema_version: int
    sample_id: str
    producer: ProducerIdentity
    session_id: str
    stream_id: str
    epoch_id: str
    sequence: int
    measurement_ref: DefinitionRef
    binding_ref: DefinitionRef
    evaluation_clock: ClockDomain
    evaluation_reading: ClockReading
    normalization: Normalization
    applied_transforms: Sequence[AppliedTransform]
    validity: ValidityState | str
    quality: Sequence[QualityFlag | str]
    observation_lineage: Sequence[ObservationLineage]
    derivation: Derivation
    freshness_age_ns: int | _Missing = _OMITTED
    _content_hash: str = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        from ._sample_validation import _validate_sample_fields
        from ._sample_wire import _measurement_sample_wire

        for name in ("applied_transforms", "quality", "observation_lineage"):
            value = getattr(self, name)
            if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray, memoryview)):
                object.__setattr__(self, name, tuple(value))
        fields = _measurement_sample_wire(self, include_hash=False)
        for phase in range(3):
            _validate_sample_fields(fields, phase)
        object.__setattr__(self, "validity", ValidityState(self.validity))
        object.__setattr__(self, "quality", tuple(QualityFlag(item) for item in self.quality))
        object.__setattr__(self, "_content_hash", _record_content_hash(fields))

    @property
    def content_hash(self) -> str:
        """Return the sample's canonical SHA-256 identity."""
        return self._content_hash


@dataclass(frozen=True, slots=True, kw_only=True)
class MeasurementFrame:
    """Preserve an acquisition instant, canonical samples and arrival evidence."""

    contract_family: str
    schema_version: int
    frame_id: str
    producer: ProducerIdentity
    session_id: str
    stream_id: str
    epoch_id: str
    sequence: int
    acquisition_clock: ClockDomain
    acquisition_reading: ClockReading
    samples: Sequence[MeasurementSample]
    observations: Sequence[RawObservation]
    acquisition_utc: UtcInstant | _Missing = _OMITTED
    acquisition_anchor: ClockAnchor | _Missing = _OMITTED
    limitations: Sequence[str] | _Missing = _OMITTED
    _content_hash: str = field(init=False, repr=False, compare=False)

    def __post_init__(self) -> None:
        from ..contracts._identity_validation import _uuid
        from ..contracts.errors import FDAUContractError
        from ._frame_validation import _FAMILY, _validate_frame_fields
        from ._frame_wire import _measurement_frame_wire

        for name in ("samples", "observations", "limitations"):
            value = getattr(self, name)
            if isinstance(value, Sequence) and not isinstance(value, (str, bytes, bytearray, memoryview)):
                object.__setattr__(self, name, tuple(value))
        try:
            fields = _measurement_frame_wire(self, include_hash=False)
            for phase in range(3):
                _validate_frame_fields(fields, phase)
            object.__setattr__(self, "_content_hash", _record_content_hash(fields))
        except FDAUContractError as error:
            try:
                identity = _uuid(self.frame_id, path="/frame_id")
            except FDAUContractError:
                identity = None
            raise type(error)(str(error), path=error.path, contract_family=_FAMILY, identity=identity) from None

    @property
    def content_hash(self) -> str:
        """Return the frame's canonical SHA-256 identity."""
        return self._content_hash
