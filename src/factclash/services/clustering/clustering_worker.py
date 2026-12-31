from factclash.core.neighbours import (
    HypothesisClusterer,
    HypothesisClusteringResult,
    HypothesisVectorStore,
)


def run_clustering_job(
    vector_store: HypothesisVectorStore,
    clusterer: HypothesisClusterer,
) -> HypothesisClusteringResult:
    hypotheses = vector_store.load_all()
    return clusterer.cluster(hypotheses)
