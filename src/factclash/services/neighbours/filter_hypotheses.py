from factclash.core.models import Hypothesis


class NeighbourSearch:
    def __init__(self):
        pass

    def exclude_self(
        self, hypothesis: Hypothesis, hypotheses: list[Hypothesis]
    ) -> list[Hypothesis]:
        id_check = hypothesis.id
        hypothesis_set = []
        for h in hypotheses:
            if h.id != id_check:
                hypothesis_set.append(h)
        return hypothesis_set
