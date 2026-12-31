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
    unclustered: list[UUID] = Field(
        ...,
        description="Hypotheses that stayed unclustered.",
    )


class HypothesisVectorStore(ABC):
    "Abstract interface for storing and retrieving embedded hypotheses"

    @abstractmethod
    def save_vector(self, hypotheses: EmbeddedHypothesis) -> None:
        "Vectore storage for the EmbeddedHypothesis"

    @abstractmethod
    def store_hypotheses(self, hypotheses: HypothesesBlock) -> None:
        "Store new hypotheses always as unclustered"

    @abstractmethod
    def load_unclustered(self) -> EmbeddedHypothesis:
        "Return list of embedded hypothesis to assing a cluster using similarity"

    @abstractmethod
    def load_all(self) -> EmbeddedHypothesis:
        "Return list of all hypotheses for reclustering purposes"

    @abstractmethod
    def save(
        self, hypotheses: Sequence[EmbeddedHypothesis], block: HypothesesBlock
    ) -> None:
        pass

    @abstractmethod
    def load_clusters(self) -> dict[int, tuple[UUID, ...]]:
        pass

    @abstractmethod
    def replace_memberships(self, result: HypothesisClusteringResult) -> None:
        pass


class HypothesisClusterer(ABC):
    """Abstract interface for clustering embedded hypotheses."""

    @abstractmethod
    def cluster(self, hypotheses: EmbeddedHypothesis) -> HypothesisClusteringResult:
        """Group embedded hypotheses into clusters."""


class TextEmbedder(ABC):
    """Abstract interface for converting text into vector embeddings."""

    @abstractmethod
    def encode(self, text: str) -> list[float]:
        """Convert a single text string into a vector embedding."""

    @abstractmethod
    def encode_batch(self, texts: list[str]) -> list[list[float]]:
        """Convert a sequence of text strings into vector embeddings."""
