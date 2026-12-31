import logging

from factclash.core.models import EmbeddedHypothesis, HypothesesBlock
from factclash.core.neighbours import HypothesisVectorStore, TextEmbedder

logger = logging.getLogger(__name__)


def save_new_hypotheses(
    vector_store: HypothesisVectorStore,
    embedder: TextEmbedder,
    hypotheses_block: HypothesesBlock,
) -> None:
    if not hypotheses_block.hypotheses:
        logger.info(
            "Empty hypotheses block (source_id=%s); returning empty clustering result",
            hypotheses_block.source_id,
        )
        return

    vector_store.store_hypotheses(hypotheses_block)
    logger.info(
        "Stored %d hypotheses (source_id=%s)",
        len(hypotheses_block.hypotheses),
        hypotheses_block.source_id,
    )

    hypothesis_ids = [h.id for h in hypotheses_block.hypotheses]
    # To do define a universal blueprint for vectorizing the hypothesis
    statements = [h.statement for h in hypotheses_block.hypotheses]

    vectors = embedder.encode_batch(statements)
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
    vector_store.save_vector(embedded_hypotheses)
    logger.info("Saved %d vectors", len(vectors))
