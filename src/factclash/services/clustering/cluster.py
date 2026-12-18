from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
from sklearn.cluster import HDBSCAN

from factclash.core.models import EmbeddedHypothesis
from factclash.core.neighbours import HypothesisClusteringResult


class ScikitCluster:
    def __init__(self, config: Mapping[str, Any] | None = None) -> None:
        self.model = HDBSCAN(**(config or {}))

    def fit(
        self,
        hypotheses: Sequence[EmbeddedHypothesis],
    ) -> HypothesisClusteringResult:
        if not hypotheses:
            return HypothesisClusteringResult(
                hypotheses=(),
                labels=np.empty(0, dtype=np.int64),
            )

        X = np.asarray([h.vector for h in hypotheses], dtype=np.float64)
        estimator = self.model.fit(X)
        return HypothesisClusteringResult.from_estimator(
            estimator=estimator,
            hypotheses=hypotheses,
        )
