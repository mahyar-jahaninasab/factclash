from spacy.language import Language
from spacy.tokens import Span

from factclash.core.claims import ClaimExtractor


class SentenceClaimExtractor(ClaimExtractor):
    """Extract verifiable claims from text using spaCy linguistic heuristics."""

    def __init__(self, nlp: Language) -> None:
        self.nlp = nlp

    def extract_sentences(self, text: list[str]) -> list[str]:
        cleaned_chunks = [chunk.strip() for chunk in text if chunk and chunk.strip()]
        if not cleaned_chunks:
            return []

        sentences: list[str] = []
        for doc in self.nlp.pipe(cleaned_chunks):
            for sent in doc.sents:
                stripped = sent.text.strip()
                if stripped:
                    sentences.append(stripped)

        return sentences

    def _is_verifiable_claim(self, sent: Span) -> bool:
        text = sent.text.strip()
        if not text or text.endswith("?"):
            return False

        if any(token.pos_ == "INTJ" for token in sent):
            return False

        root = sent.root

        has_subject = any(
            child.dep_ in ("nsubj", "nsubjpass", "expl") for child in root.children
        )
        if not has_subject and root.tag_ == "VB":
            return False

        return True

    def extract_claims(self, text: list[str]) -> list[str]:
        sentences = self.extract_sentences(text)
        if not sentences:
            return []

        claims: list[str] = []
        for doc in self.nlp.pipe(sentences):
            for sent in doc.sents:
                if self._is_verifiable_claim(sent):
                    claims.append(sent.text.strip())

        return claims
