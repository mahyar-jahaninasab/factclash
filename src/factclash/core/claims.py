from abc import ABC, abstractmethod


class ClaimExtractor(ABC):
    """Interface for turning passage text into claims.

    core/ owns the interface; implementations that need an outside library
    (spaCy) live in adapters/claim_extraction/.
    """

    @abstractmethod
    def extract_claims(self, text: list[str]) -> list[str]: ...
