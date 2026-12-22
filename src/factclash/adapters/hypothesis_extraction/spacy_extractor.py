from uuid import uuid4

from spacy.language import Language
from spacy.tokens import Span

from factclash.core.hypotheses import HypothesisExtractor, HypothesisParts


class SentenceHypothesisExtractor(HypothesisExtractor):
    """Extract verifiable hypotheses from domain-agnostic text passages using spaCy linguistic heuristics."""

    CONDITION_MARKERS: frozenset[str] = frozenset(
        {"if", "unless", "when", "whenever", "provided", "assuming"}
    )

    def __init__(self, nlp: Language) -> None:
        self.nlp = nlp

    def extract_sentences(self, texts: list[str]) -> list[str]:
        cleaned_chunks = [chunk.strip() for chunk in texts if chunk and chunk.strip()]
        if not cleaned_chunks:
            return []

        sentences: list[str] = []
        for doc in self.nlp.pipe(cleaned_chunks):
            for sent in doc.sents:
                stripped = sent.text.strip()
                if stripped:
                    sentences.append(stripped)

        return sentences

    def _is_verifiable_hypothesis(self, sent: Span) -> bool:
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

    def _analyze_span(self, sent: Span) -> HypothesisParts:
        original_sentence = sent.text.strip()
        subject: str | None = None
        negated: bool = False
        condition: str | None = None
        excluded_indices: set[int] = set()

        root = sent.root

        for child in root.children:
            if child.dep_ in ("nsubj", "nsubjpass", "expl") and subject is None:
                subtree = list(child.subtree)
                subject = "".join(t.text_with_ws for t in subtree).strip()
                excluded_indices.update(t.i for t in subtree)

            elif child.dep_ == "neg":
                negated = True
                excluded_indices.add(child.i)

            elif child.dep_ == "advcl" and condition is None:
                markers = [t.text.lower() for t in child.children if t.dep_ == "mark"]
                if any(m in self.CONDITION_MARKERS for m in markers):
                    subtree = list(child.subtree)
                    condition = "".join(t.text_with_ws for t in subtree).strip(" ,.")
                    excluded_indices.update(t.i for t in subtree)

        if not negated:
            for token in sent:
                if token.i in excluded_indices:
                    continue
                if token.dep_ == "neg" or (
                    token.dep_ == "det" and token.text.lower() == "no"
                ):
                    negated = True
                    excluded_indices.add(token.i)
                    break

        return HypothesisParts(
            id=uuid4(),
            subject=subject,
            negated=negated,
            condition=condition,
            statement=original_sentence,
        )

    def analyze_sentence(self, sentence: str) -> HypothesisParts:
        cleaned = sentence.strip()
        doc = self.nlp(cleaned)
        sents = list(doc.sents)
        if not sents:
            return HypothesisParts(id=uuid4(), statement=cleaned)
        return self._analyze_span(sents[0])

    def extract_hypotheses(self, texts: list[str]) -> list[HypothesisParts]:
        cleaned_chunks = [chunk.strip() for chunk in texts if chunk and chunk.strip()]
        if not cleaned_chunks:
            return []

        hypotheses: list[HypothesisParts] = []
        for doc in self.nlp.pipe(cleaned_chunks):
            for sent in doc.sents:
                if self._is_verifiable_hypothesis(sent):
                    hypotheses.append(self._analyze_span(sent))

        return hypotheses
