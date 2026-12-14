from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from uuid import UUID

import numpy as np
from sklearn.cluster import HDBSCAN

from factclash.core.models import EmbeddedHypothesis, HypothesesBlock


@dataclass(frozen=True)
class HypothesisClustering:
    """Result of clustering a collection of embedded hypotheses."""

    hypotheses: tuple[EmbeddedHypothesis, ...]
    labels: np.ndarray
    centroids: np.ndarray | None = None
    membership_probabilities: np.ndarray | None = None

    def __post_init__(self) -> None:
        hypotheses = tuple(self.hypotheses)
        object.__setattr__(self, "hypotheses", hypotheses)

        if len(hypotheses) != len(self.labels):
            raise ValueError(
                f"Expected {len(hypotheses)} labels, but received {len(self.labels)}."
            )

    @classmethod
    def from_estimator(
        cls,
        estimator: HDBSCAN,
        hypotheses: Sequence[EmbeddedHypothesis],
    ) -> "HypothesisClustering":
        """Create a clustering result from a fitted HDBSCAN estimator."""

        return cls(
            hypotheses=tuple(hypotheses),
            labels=estimator.labels_,
            centroids=getattr(estimator, "centroids_", None),
            membership_probabilities=getattr(estimator, "probabilities_", None),
        )


class VectorStore(ABC):
    """Abstract interface for storing and retrieving embedded hypotheses."""

    @abstractmethod
    def save(
        self,
        embedded_hypotheses: Sequence[EmbeddedHypothesis],
        hypotheses_block: HypothesesBlock,
    ) -> None: ...

    @abstractmethod
    def load(self, ids: Sequence[UUID]) -> list[EmbeddedHypothesis]: ...

    @abstractmethod
    def load_neighbours(
        self,
        vector: Sequence[float],
        threshold: float,
    ) -> list[EmbeddedHypothesis]: ...


class HypothesisClusterer(ABC):
    """Abstract interface for clustering embedded hypotheses."""

    @abstractmethod
    def fit(
        self,
        items: Sequence[EmbeddedHypothesis],
    ) -> HypothesisClustering: ...


class Embedder(ABC):
    """Abstract interface for converting text into vector embeddings."""

    @abstractmethod
    def encode(self, text: str) -> list[float]: ...

    @abstractmethod
    def encode_batch(self, texts: Sequence[str]) -> list[list[float]]: ...
