from abc import ABC, abstractmethod
from dataclasses import dataclass
from uuid import UUID

from factclash.core.models import EmbeddedHypothesis, HypothesesBlock


@dataclass(frozen=True)
class HypothesisCluster:
    cluster_id: UUID
    hypothesis_ids: tuple[UUID, ...]
    centroid: tuple[float, ...] | None = None


class VectorStore(ABC):
    @abstractmethod
    def save(
        self,
        embedded_hypotheses: list[EmbeddedHypothesis],
        hypotheses_block: HypothesesBlock,
    ) -> None: ...


class Cluster(ABC):
    @abstractmethod
    def fit(
        self,
        items: list[EmbeddedHypothesis],
    ) -> list[HypothesisCluster]: ...


class Embedder(ABC):
    @abstractmethod
    def encode(self, text: str) -> list[float]: ...

    @abstractmethod
    def batch_encode(self, texts: list[str]) -> list[list[float]]: ...

    @abstractmethod
    def decode(self, embedding: list[float]) -> str: ...
