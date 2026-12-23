from factclash.core.models import HypothesesBlock, Hypothesis, SourceType
from factclash.services.neighbours.filter_hypotheses import NeighbourSearch


def test_dont_return_myself():

    h1 = Hypothesis(
        subject="Coffee",
        statement="Coffee raises blood pressure.",
        created_by=SourceType.SYSTEM,
    )
    h2 = Hypothesis(
        subject="Water",
        statement="Water is good for you.",
        created_by=SourceType.SYSTEM,
    )

    search = NeighbourSearch()
    results = search.exclude_self(h1, [h1, h2])

    assert h1 not in results
    assert h2 in results


def test_dont_return_my_id():

    h1 = Hypothesis(
        subject="Coffee",
        statement="Coffee raises blood pressure.",
        created_by=SourceType.SYSTEM,
    )
    h2 = Hypothesis(
        subject="Coffee",
        statement="Coffee raises blood pressure.",
        created_by=SourceType.SYSTEM,
    )

    search = NeighbourSearch()
    results = search.exclude_self(h1, [h1, h2])

    assert h1 not in results
    assert h2 in results
    assert len(results) == 1


def test_empty_hypothesis():
    h1 = Hypothesis(
        subject="Coffee",
        statement="Coffee raises blood pressure.",
        created_by=SourceType.AGENT,
    )
    search = NeighbourSearch()
    result = search.exclude_self(h1, [])

    assert len(result) == 0
