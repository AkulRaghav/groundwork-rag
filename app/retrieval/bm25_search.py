"""BM25 keyword-based search as a fallback/complement to vector similarity.

BM25 captures exact keyword matches that embedding-based search might miss
(e.g., acronyms, product names, error codes). Combined with vector search,
this creates a hybrid retrieval strategy.
"""

import re
from typing import Optional

from langchain_core.documents import Document
from rank_bm25 import BM25Okapi

from app.logging_config import get_logger

logger = get_logger(__name__)


class BM25Index:
    """BM25 keyword search index built from document chunks."""

    def __init__(self):
        self._documents: list[Document] = []
        self._tokenized_corpus: list[list[str]] = []
        self._index: Optional[BM25Okapi] = None

    @property
    def is_built(self) -> bool:
        return self._index is not None and len(self._documents) > 0

    def build_index(self, documents: list[Document]) -> None:
        """Build the BM25 index from a set of documents.

        Args:
            documents: List of Document objects to index.
        """
        self._documents = documents
        self._tokenized_corpus = [self._tokenize(doc.page_content) for doc in documents]
        self._index = BM25Okapi(self._tokenized_corpus)
        logger.info("bm25_index_built", document_count=len(documents))

    def search(self, query: str, top_k: int = 6) -> list[tuple[Document, float]]:
        """Search the BM25 index for relevant documents.

        Args:
            query: The search query string.
            top_k: Number of results to return.

        Returns:
            List of (Document, BM25_score) tuples sorted by relevance.
        """
        if not self.is_built:
            logger.warning("bm25_search_on_empty_index")
            return []

        tokenized_query = self._tokenize(query)
        scores = self._index.get_scores(tokenized_query)

        # Get top-k indices sorted by score descending
        scored_indices = sorted(enumerate(scores), key=lambda x: x[1], reverse=True)[
            :top_k
        ]

        results = []
        for idx, score in scored_indices:
            if score > 0:  # Only include documents with non-zero BM25 score
                results.append((self._documents[idx], float(score)))

        return results

    @staticmethod
    def _tokenize(text: str) -> list[str]:
        """Simple whitespace + punctuation tokenization with lowercasing."""
        # Remove punctuation, lowercase, split on whitespace
        text = re.sub(r"[^\w\s]", " ", text.lower())
        return [token for token in text.split() if len(token) > 1]


# Module-level singleton
_bm25_index: Optional[BM25Index] = None


def get_bm25_index() -> BM25Index:
    """Get or create the BM25 index singleton."""
    global _bm25_index
    if _bm25_index is None:
        _bm25_index = BM25Index()
    return _bm25_index
