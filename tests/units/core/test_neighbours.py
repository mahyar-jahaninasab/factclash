from typing import Sequence

from factclash.core.models import EmbeddedHypothesis, HypothesesBlock
from factclash.core.neighbours import (
    HypothesisClusterer,
    HypothesisClusteringResult,
    HypothesisVectorStore,
    TextEmbedder,
)


class FakeTextEmbedder(TextEmbedder):
    """Test double for TextEmbedder.

    Step 1 never calls the embedder (empty block short-circuits before
    embedding); if the function under test does, fail loudly.
    """

    def encode(self, text: str) -> list[float]:
        raise NotImplementedError("FakeTextEmbedder.encode not needed in step 1")

    def encode_batch(self, texts: Sequence[str]) -> list[list[float]]:
        raise NotImplementedError("FakeTextEmbedder.encode_batch not needed in step 1")


class InMemoryHypothesisVectorStore(HypothesisVectorStore):
    """Test double for HypothesisVectorStore.

    Only load_all has real behaviour in step 1: an empty store returns [].
    """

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
