from sklearn.cluster import HDBSCAN

from factclash.core.models import EmbeddedHypothesis
from factclash.core.neighbours import HypothesisClusterer, HypothesisClusteringResult


def build_hdbscan(
    n_rows: int, min_cluster_size_floor: int, min_samples: int
) -> HDBSCAN:
    raise NotImplementedError("build_hdbscan is not implemented yet")


class HdbscanClusterer(HypothesisClusterer):
    def __init__(self, min_cluster_size_floor: int = 10, min_samples: int = 10) -> None:
        pass

    def cluster(self, hypotheses: EmbeddedHypothesis) -> HypothesisClusteringResult:
        raise NotImplementedError("HdbscanClusterer.cluster is not implemented yet")
