import pytest

from factclash.core.models import Hypothesis, SourceType
from factclash.services.clustering.cluster import ScikitCluster


class FakeEmbedder:
    def vectorize(self, words: list[str]) -> list[float]:
        return [0.2] * len(words)


@pytest.fixture
def fake_embedder() -> FakeEmbedder:
    return FakeEmbedder()


def test_scikit_cluster(fake_embedder: FakeEmbedder) -> None:
    hypotheses = [
        Hypothesis(subject="All of our examples about coffee",
            created_by=SourceType.AGENT),
        Hypothesis(statement="We have no better example than the coffee example",
            created_by=SourceType.AGENT,
        ),
    ]

    cluster = ScikitCluster(embedder=fake_embedder)
    result = cluster.fit(hypotheses)
    assert result is not None
