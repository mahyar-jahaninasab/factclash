import logging

from factclash.core.models import EmbeddedHypothesis, HypothesesBlock, Hypothesis
from factclash.core.neighbours import (
    HypothesisCluster,
    HypothesisClusterer,
    HypothesisClusteringResult,
    HypothesisVectorStore,
    TextEmbedder,
)

logger = logging.getLogger(__name__)


class HypothesisIngestor:
    """Orchestrates storing, embedding and clustering newly extracted hypotheses."""

    def __init__(
        self,
        vector_store: HypothesisVectorStore,
        clusterer: HypothesisClusterer,
        embedder: TextEmbedder,
    ) -> None:
        self._vector_store = vector_store
        self._clusterer = clusterer
        self._embedder = embedder

    def save_new_hypotheses(
        self, hypotheses_block: HypothesesBlock
    ) -> HypothesisClusteringResult:
        if not hypotheses_block.hypotheses:
            logger.info(
                "Empty hypotheses block (source_id=%s); returning empty clustering result",
                hypotheses_block.source_id,
            )
            return HypothesisClusteringResult(
                clusters=[]
            )


        self._vector_store.store_hypotheses(hypotheses_block)
        logger.info(
            "Stored %d hypotheses (source_id=%s)",
            len(hypotheses_block.hypotheses),
            hypotheses_block.source_id,
        )

        hypothesis_ids = [h.id for h in hypotheses_block.hypotheses]
        statements = [self.blueprint(h) for h in hypotheses_block.hypotheses]

        vectors = self._embedder.encode_batch(statements)
        if len(vectors) != len(hypothesis_ids):
            raise ValueError(
                f"encode_batch returned {len(vectors)} vectors for "
                f"{len(hypothesis_ids)} hypotheses (source_id={hypotheses_block.source_id})"
            )
        logger.info("Embedded %d hypotheses", len(vectors))

        embedded_hypotheses = EmbeddedHypothesis(
                    hypothesis_id=hypothesis_ids,
                    vector=vectors,
                )
        self._vector_store.save_vector(embedded_hypotheses)
        logger.info("Saved %d vectors", len(vectors))
        unclustered = HypothesisCluster(label = -1, 
                                        hypothesis_ids = hypothesis_ids)
        return HypothesisClusteringResult(clusters=[unclustered])
    
    def clustering(self) -> HypothesisClusteringResult: 
        hypotheses = self._vector_store.load_all()
        return self._clusterer.cluster(hypotheses)
    
    def blueprint(self, h: Hypothesis):
        #To do define a universal blueprint for vectorizing the hypothesis 
        return h.statement


