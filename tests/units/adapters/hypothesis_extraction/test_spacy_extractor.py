import pytest
import spacy

from factclash.adapters.hypothesis_extraction.spacy_extractor import (
    SentenceHypothesisExtractor,
)


@pytest.fixture(scope="module")
def nlp():
    model = spacy.load("en_core_web_md")
    return model


def test_hypothesis_inheritence_of_id_source(nlp):

    passages = [
        "Hello, this note covers the payments cluster. ",
        "The cluster runs 3 replicas. ",
        "Server srv-prod-01 is running. ",
        "If traffic spikes, the cluster scales to 10. ",
        "The nightly backup might be running late. ",
        "Please check the dashboard before deploying.",
    ]

    expected_hypotheses = [
        "The cluster runs 3 replicas.",
        "Server srv-prod-01 is running.",
        "If traffic spikes, the cluster scales to 10.",
        "The nightly backup might be running late. ",
    ]

    hypothesis_break = SentenceHypothesisExtractor(nlp)
    hypotheses = hypothesis_break.extract_hypotheses(passages)
    actual_hypotheses = [nlp(text) for text in hypotheses]
    extracted_hypotheses = [nlp(text) for text in expected_hypotheses]

    assert len(expected_hypotheses) == len(hypotheses)

    for hypothesis in actual_hypotheses:
        best = max(extracted_hypotheses, key=lambda d: hypothesis.similarity(d))
        assert hypothesis.similarity(best) > 0.9
