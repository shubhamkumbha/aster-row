import math
import re
from collections import Counter
from dataclasses import dataclass

from app.retrieval.chunker import DocumentChunk


@dataclass
class RetrievalResult:
    chunk: DocumentChunk
    lexical_score: float
    authority_score: float
    final_score: float


class LexicalRetriever:
    def __init__(self, chunks: list[DocumentChunk]):
        self.chunks = chunks

        self.document_frequencies = self._build_document_frequencies()
        self.total_documents = len(chunks)

    def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[RetrievalResult]:
        query_terms = self._tokenize(query)

        if not query_terms:
            return []

        results: list[RetrievalResult] = []

        for chunk in self.chunks:
            lexical_score = self._score_chunk(
                query_terms,
                chunk,
            )

            if lexical_score <= 0:
                continue

            authority_score = self._authority_score(chunk)

            final_score = (
                lexical_score
                + authority_score
            )

            results.append(
                RetrievalResult(
                    chunk=chunk,
                    lexical_score=lexical_score,
                    authority_score=authority_score,
                    final_score=final_score,
                )
            )

        results.sort(
            key=lambda result: result.final_score,
            reverse=True,
        )

        return results[:top_k]

    def _score_chunk(
        self,
        query_terms: list[str],
        chunk: DocumentChunk,
    ) -> float:
        document_terms = self._tokenize(chunk.content)

        if not document_terms:
            return 0.0

        term_counts = Counter(document_terms)

        score = 0.0

        for term in query_terms:
            term_frequency = term_counts.get(term, 0)

            if term_frequency == 0:
                continue

            document_frequency = self.document_frequencies.get(
                term,
                0,
            )

            inverse_document_frequency = math.log(
                (self.total_documents + 1)
                / (document_frequency + 1)
            ) + 1

            score += (
                term_frequency
                * inverse_document_frequency
            )

        return score

    def _authority_score(
        self,
        chunk: DocumentChunk,
    ) -> float:
        metadata = chunk.metadata

        score = 0.0

        # Current documents are preferred.
        if metadata.status == "active":
            score += 5.0

        elif metadata.status == "superseded":
            score -= 5.0

        elif metadata.status == "draft":
            score -= 10.0

        # Official policy is preferred.
        if metadata.policy_authority == "official":
            score += 5.0

        elif metadata.policy_authority == "none":
            score -= 10.0

        # Documents explicitly allowed to answer customers
        # receive a positive score.
        if metadata.customer_answering:
            score += 3.0

        else:
            score -= 5.0

        return score

    def _build_document_frequencies(self) -> dict[str, int]:
        frequencies: Counter[str] = Counter()

        for chunk in self.chunks:
            terms = set(
                self._tokenize(chunk.content)
            )

            frequencies.update(terms)

        return dict(frequencies)

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        return re.findall(
            r"\b[a-zA-Z0-9]+\b",
            text.lower(),
        )