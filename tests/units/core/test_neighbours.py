import pytest

from factclash.core.models import EmbeddedHypothesis, HypothesesBlock
from factclash.core.neighbours import (
    HypothesisClusterer,
    HypothesisClusteringResult,
    HypothesisVectorStore,
    TextEmbedder,
)
from factclash.services.ingestion.manage_ingestion import HypothesisIngestor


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


class FakeHypothesisClusterer(HypothesisClusterer):
    def cluster(
        self,
        hypotheses: EmbeddedHypothesis,
    ) -> HypothesisClusteringResult:
        raise NotImplementedError("FakeHypothesisClusterer.cluster not needed yet")


@pytest.fixture()
def hypothesis_ingestor():
    vs = InMemoryHypothesisVectorStore()
    c = FakeHypothesisClusterer()
    embed = FakeTextEmbedder()
    return HypothesisIngestor(vs, c, embed)


def test_save_new_hypotheses_is_empty(hypothesis_ingestor):
    block = HypothesesBlock()
    result = hypothesis_ingestor.save_new_hypotheses(block)
    assert result is None

def test_empty_block_saves_nothing(hypothesis_ingestor):
    block = HypothesesBlock()


