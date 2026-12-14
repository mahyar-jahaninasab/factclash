import pytest


class FakeEmbedder:
    def vectorize(self, words: list[str]) -> list[float]:
        return [0.2] * len(words)


@pytest.fixture
def fake_embedder() -> FakeEmbedder:
    return FakeEmbedder()
