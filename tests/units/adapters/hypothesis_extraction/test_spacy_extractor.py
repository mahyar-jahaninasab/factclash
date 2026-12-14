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


def test_negated_hypothesis(nlp):
    passages = ["Server srv-prod-01 IS RUNNING.", "Server srv-prod-01 IS NOT RUNNING."]

    extractor = SentenceHypothesisExtractor(nlp)
    hypotheses = extractor.extract_hypotheses(passages)

    assert not hypotheses[0].negated
    assert hypotheses[1].negated


def test_hypothesis_has_subject(nlp):
    passages = ["The cluster runs 5 replicas.", "The cluster runs 3 replicas."]

    extractor = SentenceHypothesisExtractor(nlp)
    hypotheses = extractor.extract_hypotheses(passages)

    assert hypotheses[0].subject == "The cluster"
    assert hypotheses[0].statement == passages[0]
    assert hypotheses[1].subject == "The cluster"
    assert hypotheses[1].statement == passages[1]


def test_hypothesis_condition_extracted(nlp):
    passages = ["If traffic spikes, the cluster scales to 10."]

    extractor = SentenceHypothesisExtractor(nlp)
    hypotheses = extractor.extract_hypotheses(passages)

    assert hypotheses[0].condition == "If traffic spikes"
    assert hypotheses[0].subject == "the cluster"
    assert hypotheses[0].statement == passages[0]


def test_non_hypothesis_statements(nlp):
    passages = ["How are you doing today?", "Restart the server.", "hello"]

    extractor = SentenceHypothesisExtractor(nlp)
    hypotheses = extractor.extract_hypotheses(passages)

    assert len(hypotheses) == 0


def test_weak_hypothesis(nlp):
    passages = ["The nightly backup might be running late."]

    extractor = SentenceHypothesisExtractor(nlp)
    hypotheses = extractor.extract_hypotheses(passages)

    assert hypotheses[0].statement == passages[0]
    assert hypotheses[0].subject == "The nightly backup"


def test_hypothesis_without_a_subject(nlp):
    passages = ["Latency above 300 ms since Monday."]

    extractor = SentenceHypothesisExtractor(nlp)
    hypotheses = extractor.extract_hypotheses(passages)

    assert hypotheses[0].subject is None
