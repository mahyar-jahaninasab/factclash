from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Self
from uuid import UUID, uuid4

import numpy as np
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sklearn.cluster import HDBSCAN

from factclash.core.models import EmbeddedHypothesis, HypothesesBlock


class HypothesisClusteringResult(BaseModel):
    """Result of clustering a collection of embedded hypotheses."""

    model_config = ConfigDict(
        frozen=True,
        arbitrary_types_allowed=True,
    )

    hypotheses: tuple[EmbeddedHypothesis, ...] = Field(
        ...,
        description="Ordered tuple of embedded hypotheses included in the clustering result.",
    )
    labels: np.ndarray = Field(
        ...,
        description="Cluster label assigned to each hypothesis, aligned by index with hypotheses.",
    )
    id: UUID = Field(
        default_factory=uuid4,
        description="Unique identifier scoped to this clustering result.",
    )
    centroids: np.ndarray | None = Field(
        default=None,
        description="Optional array of cluster centroid vectors computed by the estimator.",
    )
    membership_probabilities: np.ndarray | None = Field(
        default=None,
        description="Optional array of cluster membership probabilities for each hypothesis.",
    )

    @model_validator(mode="after")
    def validate_clustering_arrays(self) -> Self:
        hypothesis_count = len(self.hypotheses)

        if self.labels.ndim != 1 or len(self.labels) != hypothesis_count:
            raise ValueError(
                f"Expected a 1D labels array of length {hypothesis_count}, "
                f"but received shape {self.labels.shape}."
            )

        if self.membership_probabilities is not None and (
            self.membership_probabilities.ndim != 1
            or len(self.membership_probabilities) != hypothesis_count
        ):
            raise ValueError(
                f"Expected a 1D membership_probabilities array of length {hypothesis_count}, "
                f"but received shape {self.membership_probabilities.shape}."
            )

        return self

    @classmethod
    def from_estimator(
        cls,
        estimator: HDBSCAN,
        hypotheses: Sequence[EmbeddedHypothesis],
    ) -> Self:
        """Create a clustering result from a fitted HDBSCAN estimator."""
        if not hasattr(estimator, "labels_"):
            raise ValueError(
                "HDBSCAN estimator must be fitted before creating a clustering result."
            )

        return cls(
            hypotheses=tuple(hypotheses),
            labels=estimator.labels_,
            centroids=getattr(estimator, "centroids_", None),
            membership_probabilities=getattr(estimator, "probabilities_", None),
        )


class HypothesisVectorStore(ABC):
    """Abstract interface for storing and retrieving embedded hypotheses."""

    @abstractmethod
    def save(
        self,
        hypotheses: Sequence[EmbeddedHypothesis],
        block: HypothesesBlock,
    ) -> None: ...

    @abstractmethod
    def load(self, hypothesis_ids: Sequence[UUID]) -> list[EmbeddedHypothesis]: ...

    @abstractmethod
    def find_neighbours(
        self,
        query_vector: Sequence[float],
        threshold: float,
    ) -> list[EmbeddedHypothesis]: ...


class HypothesisClusterer(ABC):
    """Abstract interface for clustering embedded hypotheses."""

    @abstractmethod
    def cluster(
        self,
        hypotheses: Sequence[EmbeddedHypothesis],
    ) -> HypothesisClusteringResult: ...


class TextEmbedder(ABC):
    """Abstract interface for converting text into vector embeddings."""

    @abstractmethod
    def encode(self, text: str) -> list[float]: ...

    @abstractmethod
    def encode_batch(self, texts: Sequence[str]) -> list[list[float]]: ...
