from abc import ABC, abstractmethod


class HypothesisExtractor(ABC):
    """Interface for turning passage text into hypotheses.

    core/ owns the interface; implementations that need an outside library
    (spaCy) live in adapters/hypothesis_extraction/.
    """

    @abstractmethod
    def extract_hypotheses(self, text: list[str]) -> list[str]: ...
