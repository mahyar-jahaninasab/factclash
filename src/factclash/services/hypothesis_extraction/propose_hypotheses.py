from factclash.api.schemas import ContextBlock
from factclash.core.hypotheses import HypothesisExtractor
from factclash.core.models import HypothesesBlock, Hypothesis, SourceType


def propose_hypotheses(
    extractor: HypothesisExtractor, block: ContextBlock
) -> HypothesesBlock:
    """Turn one request block into a HypothesesBlock of PROPOSED hypotheses."""
    created_by = SourceType.from_api_source(block.source_type.value)
    metadata = block.metadata.model_dump(exclude_none=True) if block.metadata else {}
    score = metadata.get("score")

    hypotheses = [
        Hypothesis(
            subject=part.subject,
            statement=part.statement,
            negated=part.negated,
            condition=part.condition,
            score=score,
            created_by=created_by,
        )
        for part in extractor.extract_hypotheses(block.passages)
    ]

    return HypothesesBlock(
        source_id=block.id,
        hypotheses=hypotheses,
        source_metadata=metadata,
    )
