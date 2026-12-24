from abc import ABC, abstractmethod
from collections.abc import Sequence
from uuid import UUID, uuid4

from pydantic import BaseModel, ConfigDict, Field

from factclash.core.models import EmbeddedHypothesis, HypothesesBlock


class HypothesisCluster(BaseModel):
    """A single cluster label and the IDs of its member hypotheses."""

    model_config = ConfigDict(frozen=True)

    label: int = Field(
        ...,
        description="Temporary integer label identifying the cluster.",
    )
    hypothesis_ids: list[UUID] = Field(
        ...,
        description="IDs of the hypotheses assigned to this cluster.",
    )


class HypothesisClusteringResult(BaseModel):
    """Result of clustering a collection of embedded hypotheses."""

    model_config = ConfigDict(frozen=True)

    id: UUID = Field(
        default_factory=uuid4,
        description="Unique identifier for this clustering result.",
    )
    clusters: list[HypothesisCluster] = Field(
        ...,
        description="Clusters formed from the embedded hypotheses.",
    )
    unclustered_hypothesis_ids: list[UUID] = Field(
        ...,
        description="IDs of unclustered (noise) hypotheses with label -1.",
    )


class HypothesisVectorStore(ABC):
    """Abstract interface for storing and retrieving embedded hypotheses."""

    @abstractmethod
    def save(
        self,
        hypotheses: Sequence[EmbeddedHypothesis],
        block: HypothesesBlock,
    ) -> None:
        """Persist embedded hypotheses associated with a hypotheses block."""

    @abstractmethod
    def load(self, hypothesis_ids: Sequence[UUID]) -> list[EmbeddedHypothesis]:
        """Retrieve embedded hypotheses matching the given IDs."""

    @abstractmethod
    def find_neighbors(
        self,
        query_vector: Sequence[float],
        threshold: float,
    ) -> list[EmbeddedHypothesis]:
        """Find embedded hypotheses within the similarity threshold of a query vector."""


class HypothesisClusterer(ABC):
    """Abstract interface for clustering embedded hypotheses."""

    @abstractmethod
    def cluster(
        self,
        hypotheses: Sequence[EmbeddedHypothesis],
    ) -> HypothesisClusteringResult:
        """Group embedded hypotheses into clusters."""


class TextEmbedder(ABC):
    """Abstract interface for converting text into vector embeddings."""

    @abstractmethod
    def encode(self, text: str) -> list[float]:
        """Convert a single text string into a vector embedding."""

    @abstractmethod
    def encode_batch(self, texts: Sequence[str]) -> list[list[float]]:
        """Convert a sequence of text strings into vector embeddings."""
