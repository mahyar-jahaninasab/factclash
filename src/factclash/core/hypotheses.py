from abc import ABC, abstractmethod
from uuid import UUID, uuid4

from pydantic import BaseModel, Field


class HypothesisParts(BaseModel):
    id: UUID = Field(
        default=uuid4(),
        description="ID used to track embedded hypothesis and parts through the system",
    )
    subject: str | None = Field(
        default=None,
        description=(
            "The entity, actor, or noun phrase performing the action or being described "
            "(e.g., 'The system', 'The patient')."
        ),
    )
    negated: bool = Field(
        default=False,
        description=(
            "True if the statement is negated (e.g., contains 'not', 'never', 'no'), "
            "flipping the claim to false or non-occurring."
        ),
    )
    condition: str | None = Field(
        default=None,
        description=(
            "The conditional clause or requirement under which the statement holds true "
            "(e.g., 'if the temperature exceeds 50C', 'unless authorized')."
        ),
    )
    statement: str = Field(
        ...,
        description="The source sentence representing the hypothesis statement.",
    )


class HypothesisExtractor(ABC):
    """Interface for extracting structured hypotheses from text passages."""

    @abstractmethod
    def extract_hypotheses(self, texts: list[str]) -> list[HypothesisParts]: ...

    @abstractmethod
    def analyze_sentence(self, sentence: str) -> HypothesisParts: ...
