from factclash.api.dependencies import get_nlp_analyzer_model
from factclash.api.schemas import ContextBlock, GenerationSourceMetadata, SourceType
from factclash.core.hypotheses import HypothesisExtractor, HypothesisParts
from factclash.services.hypothesis_extraction.propose_hypotheses import (
    propose_hypotheses,
)


class FakeHypothesisPart(HypothesisExtractor):
    def extract_hypotheses(self, texts):
        return [
            HypothesisParts(subject=part[0], statement="".join(part)) for part in texts
        ]

    def analyze_sentence(self, sentence: str):
        return sentence


def test_once_per_process_nlp_model():
    model_1 = get_nlp_analyzer_model()
    model_2 = get_nlp_analyzer_model()

    assert model_1 is model_2


def test_propose_hypotheses_for_a_generation_block():

    metadata = GenerationSourceMetadata(score=0.8, turn_number=1)
    block = ContextBlock(
        source_type=SourceType.GENERATION,
        passages=["The service is currently available", "My tea is cold now"],
        metadata=metadata,
    )

    hypotheses_block = propose_hypotheses(FakeHypothesisPart(), block)

    assert hypotheses_block.source_id == block.id
    for hypothesis in hypotheses_block.hypotheses:
        assert hypothesis.created_by.value == "agent"
        assert hypothesis.score == 0.8
