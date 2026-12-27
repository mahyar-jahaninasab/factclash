import hashlib
import json
from datetime import datetime, timezone
from enum import Enum
from typing import Optional
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, model_validator

from factclash.core.helpers import _normalize_text, _utc_iso


class SourceType(Enum):
    """Where a statement came from.

    The API's source types map onto it: retrieval and search -> SYSTEM,
    generation -> AGENT, prompt -> USER.
    """

    USER = "user"
    AGENT = "agent"
    SYSTEM = "system"

    @classmethod
    def from_api_source(cls, api_source: str) -> "SourceType":
        """Map an API source type value ("retrieval", "search", "generation", "prompt")."""
        mapping = {
            "retrieval": cls.SYSTEM,
            "search": cls.SYSTEM,
            "generation": cls.AGENT,
            "prompt": cls.USER,
        }
        try:
            return mapping[api_source]
        except KeyError:
            raise ValueError(f"Unknown API source type: {api_source!r}") from None


class FactSensitivity(Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"


class FactStatus(Enum):
    ACCEPTED = "accepted"
    DISPUTED = "disputed"
    SUPERSEDED = "superseded"
    RETRACTED = "retracted"


class EvidenceType(Enum):
    DOCUMENT = "document"
    OBSERVATION = "observation"
    MEASUREMENT = "measurement"
    RECORD = "record"
    ASSERTION = "assertion"


class HypothesisStatus(Enum):
    PROPOSED = "proposed"
    CONFIRMED = "confirmed"
    ADOPTED = "adopted"
    REFUTED = "refuted"
    ABANDONED = "abandoned"


class PremiseStatus(Enum):
    ACTIVE = "active"
    INVALIDATED = "invalidated"
    WITHDRAWN = "withdrawn"


class Source(BaseModel):
    id: UUID = Field(description="Unique identifier for the source")
    source_type: SourceType = Field(
        description="Category of the source (user, agent, system)"
    )
    name: str = Field(description="Display name of the source")
    reliability: float = Field(description="Assessed reliability score of the source")
    uri: Optional[HttpUrl] = Field(
        default=None, description="Location URL of the original source"
    )


class Fact(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: UUID = Field(description="Unique identifier for the Fact")
    subject: str = Field(description="What the Fact is about")
    statement: str = Field(description="The proposition accepted as factual truth")
    scope: tuple[str, ...] = Field(description="Context in which the Fact holds")
    sensitivity: FactSensitivity = Field(description="Access classification level")
    valid_from: Optional[datetime] = Field(
        default=None, description="Start of validity period in the real world"
    )
    valid_until: Optional[datetime] = Field(
        default=None, description="End of validity period in the real world"
    )
    evidence_ids: list[UUID] = Field(
        description="List of supporting evidence identifiers"
    )
    verification_id: UUID = Field(description="Reference to the verification process")
    created_at: datetime = Field(description="Timestamp when the Fact was recorded")
    source: Source = Field(description="Source information for the Fact")
    fingerprint: str = Field(
        default="", description="SHA-256 computed hash used for duplicate detection"
    )

    @model_validator(mode="after")
    def validate_evidence(self) -> "Fact":
        if not self.evidence_ids:
            raise ValueError("A fact must have at least one piece of evidence")
        return self

    @model_validator(mode="after")
    def compute_fingerprint_eagerly(self) -> "Fact":
        payload = {
            "subject": _normalize_text(self.subject),
            "statement": _normalize_text(self.statement),
            "scope": self.scope,
            "valid_from": _utc_iso(self.valid_from),
            "valid_until": _utc_iso(self.valid_until),
        }
        blob = json.dumps(
            payload, sort_keys=True, separators=(",", ":"), ensure_ascii=False
        )
        computed = hashlib.sha256(blob.encode("utf-8")).hexdigest()
        object.__setattr__(self, "fingerprint", computed)
        return self


class CurrentFactStatus(BaseModel):
    id: UUID = Field(description="Unique identifier for the status change record")
    fact_id: UUID = Field(description="Reference to the Fact whose status changed")
    status: FactStatus = Field(description="New status applied to the Fact")
    reason: Optional[str] = Field(
        default=None, description="Explanation or rationale for the status change"
    )
    changed_at: datetime = Field(
        description="Timestamp when the status change occurred"
    )


class Evidence(BaseModel):
    id: UUID = Field(description="Unique identifier for the evidence")
    source_id: UUID = Field(
        description="Reference to the Source where this evidence originated"
    )
    evidence_type: EvidenceType = Field(description="Category of the evidence")
    content: list[str] = Field(description="The evidence payload content")
    observed_at: Optional[datetime] = Field(
        default=None, description="Timestamp when the evidence was produced or observed"
    )
    collected_at: datetime = Field(
        description="Timestamp when the system received the evidence"
    )


class Hypothesis(BaseModel):
    id: UUID = Field(
        default_factory=uuid4,
        description="Unique identifier for the Hypothesis, assigned when it is proposed",
    )
    subject: str | None = Field(
        default=None,
        description="What the Hypothesis is about (Reference or Text). None when the sentence has no grammatical subject",
    )
    statement: str = Field(
        frozen=True,
        description="The unverified proposition, as written in the source sentence. Immutable",
    )
    negated: bool = Field(
        default=False,
        description="True when the statement is negated, otherwise false/unknown.",
    )
    condition: str | None = Field(
        default=None,
        description="The 'if' part of a conditional statement, kept apart from the proposition.",
        examples=["traffic spikes", None],
    )
    score: Optional[float] = Field(
        default=None,
        description="The source's own accuracy estimate, copied from the request's metadata score. None when the caller sends none",
    )
    status: HypothesisStatus = Field(
        default=HypothesisStatus.PROPOSED,
        description="Current status (proposed, confirmed, adopted, refuted, abandoned). Starts as proposed",
    )
    created_at: datetime = Field(
        default_factory=lambda: datetime.now(timezone.utc),
        description="Timestamp when the Hypothesis was created (UTC)",
    )
    created_by: SourceType = Field(
        description="Where the statement came from (User / Agent / System), mapped from the request's source type"
    )


class Premise(BaseModel):
    id: UUID = Field(description="Unique identifier for the Premise")
    statement: str = Field(
        frozen=True,
        description="The assumed proposition for a line of reasoning. Immutable",
    )
    scope: tuple[str, ...] = Field(
        frozen=True,
        description="Context in which the proposition is assumed true. Immutable",
    )
    sensitivity: FactSensitivity = Field(description="Access classification level")
    confidence: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Confidence score associated with the assumed proposition",
    )
    status: PremiseStatus = Field(
        description="Current status (active, invalidated, withdrawn)"
    )
    created_at: datetime = Field(description="Timestamp when the Premise was recorded")
    created_by: SourceType = Field(
        description="Actor (User / Agent / System) who adopted the Premise"
    )


class HypothesesBlock(BaseModel):
    """Container grouping extracted hypotheses and provenance metadata."""

    model_config = ConfigDict(str_strip_whitespace=True)

    source_id: UUID = Field(
        default_factory=uuid4,
        description="Id of the request block the hypotheses came from",
    )
    hypotheses: list[Hypothesis] = Field(
        default_factory=list,
        description="Hypotheses extracted from this block's passages.",
    )
    source_metadata: dict[str, float | str] = Field(
        default_factory=dict,
        description="The block's metadata (e.g. score, provider). Empty when the caller sends none.",
    )


class EmbeddedHypothesis(BaseModel):
    hypothesis_id: list[UUID] = Field(
        ..., description="Unique identifier of the source hypothesis."
    )
    vector: list[list[float]] = Field(
        ...,
        min_length=1,
        description="Dense embedding vector representing the hypothesis.",
    )
