from factclash.core.neighbours import HypothesisClustering


class ScikitCluster(HypothesisClustering):
    def fit(self, items):
        return items
