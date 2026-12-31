from collections.abc import Sequence
from uuid import UUID

from factclash.core.models import EmbeddedHypothesis, HypothesesBlock
from factclash.core.neighbours import (
    HypothesisClusterer,
    HypothesisClusteringResult,
    HypothesisVectorStore,
    TextEmbedder,
)
from factclash.services.clustering.save_new_hypotheses import save_new_hypotheses


class FakeTextEmbedder(TextEmbedder):
    def encode(self, text: str) -> list[float]:
        raise NotImplementedError("FakeTextEmbedder.encode not needed in step 1")

    def encode_batch(self, texts: list[str]) -> list[list[float]]:
        raise NotImplementedError("FakeTextEmbedder.encode_batch not needed in step 1")


class InMemoryHypothesisVectorStore(HypothesisVectorStore):
    def __init__(self) -> None:
        self._embedded: EmbeddedHypothesis = EmbeddedHypothesis(
            hypothesis_id=[], vector=[[]]
        )

    def save_vector(self, hypotheses: EmbeddedHypothesis) -> None:
        raise NotImplementedError("save_vector not needed in step 1")

    def store_hypotheses(self, hypotheses: HypothesesBlock) -> None:
        raise NotImplementedError("store_hypotheses not needed in step 1")

    def load_unclustered(self) -> EmbeddedHypothesis:
        raise NotImplementedError("load_unclustered not needed in step 1")

    def load_all(self) -> EmbeddedHypothesis:
        return self._embedded

    def save(
        self, hypotheses: Sequence[EmbeddedHypothesis], block: HypothesesBlock
    ) -> None:
        pass

    def load_clusters(self) -> dict[int, tuple[UUID, ...]]:
        raise NotImplementedError("load_clusters not needed in step 1")

    def replace_memberships(self, result: HypothesisClusteringResult) -> None:
        pass


class RecordingVectorStore(InMemoryHypothesisVectorStore):
    def __init__(self) -> None:
        super().__init__()
        self.write_calls: list[str] = []

    def save_vector(self, hypotheses: EmbeddedHypothesis) -> None:
        self.write_calls.append("save_vector")

    def store_hypotheses(self, hypotheses: HypothesesBlock) -> None:
        self.write_calls.append("store_hypotheses")

    def save(
        self, hypotheses: Sequence[EmbeddedHypothesis], block: HypothesesBlock
    ) -> None:
        self.write_calls.append("save")


class FakeHypothesisClusterer(HypothesisClusterer):
    def cluster(
        self,
        hypotheses: EmbeddedHypothesis,
    ) -> HypothesisClusteringResult:
        raise NotImplementedError("FakeHypothesisClusterer.cluster not needed yet")


def test_save_new_hypotheses_is_empty():
    block = HypothesesBlock()
    result = save_new_hypotheses(
        InMemoryHypothesisVectorStore(), FakeTextEmbedder(), block
    )
    assert result is None


def test_empty_block_saves_nothing():
    block = HypothesesBlock()
    store = RecordingVectorStore()

    save_new_hypotheses(store, FakeTextEmbedder(), block)

    assert store.write_calls == []
