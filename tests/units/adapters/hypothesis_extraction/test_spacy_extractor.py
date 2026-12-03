import pytest
import spacy

from factclash.adapters.hypothesis_extraction.spacy_extractor import (
    SentenceHypothesisExtractor,
)


@pytest.fixture(scope="module")
def nlp():
    return spacy.load("en_core_web_md")


def test_hypothesis_inheritance_from_passages(nlp):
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
        "The nightly backup might be running late.",
    ]

    extractor = SentenceHypothesisExtractor(nlp)
    hypotheses = extractor.extract_hypotheses(passages)

    assert len(hypotheses) == len(expected_hypotheses)

    actual_docs = [nlp(parts.statement) for parts in hypotheses]
    expected_docs = [nlp(text) for text in expected_hypotheses]

    for doc in actual_docs:
        best = max(expected_docs, key=lambda target: doc.similarity(target))
        assert doc.similarity(best) > 0.9
