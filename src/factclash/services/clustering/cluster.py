from factclash.core.neighbours import Cluster


class ScikitCluster(Cluster):
    def __init__(self) -> None:
        super().__init__()

        def fit(self, items):
            return items
