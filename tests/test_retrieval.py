"""Unit tests for retrieval ranking and hybrid search logic."""

from langchain_core.documents import Document

from app.retrieval.bm25_search import BM25Index
from app.retrieval.hybrid_search import reciprocal_rank_fusion
from app.retrieval.reranker import simple_rerank


class TestBM25Index:
    """Tests for BM25 keyword search."""

    def test_empty_index_returns_nothing(self):
        index = BM25Index()
        results = index.search("test query")
        assert results == []

    def test_builds_index_and_searches(self):
        docs = [
            Document(
                page_content="Python is a programming language",
                metadata={"source": "a"},
            ),
            Document(
                page_content="JavaScript runs in browsers", metadata={"source": "b"}
            ),
            Document(
                page_content="Python web frameworks include Django and Flask",
                metadata={"source": "c"},
            ),
        ]
        index = BM25Index()
        index.build_index(docs)
        assert index.is_built

        results = index.search("Python programming", top_k=2)
        assert len(results) > 0
        # Python docs should rank higher
        top_doc = results[0][0]
        assert "Python" in top_doc.page_content

    def test_no_results_for_unrelated_query(self):
        docs = [
            Document(
                page_content="Only about cats and dogs", metadata={"source": "pets"}
            ),
        ]
        index = BM25Index()
        index.build_index(docs)

        results = index.search("quantum physics equations", top_k=3)
        # BM25 should return empty or very low scores for completely unrelated terms
        assert (
            all(score == 0 or len(results) == 0 for _, score in results)
            or len(results) == 0
        )


class TestReciprocalRankFusion:
    """Tests for RRF merging logic."""

    def test_empty_rankings(self):
        result = reciprocal_rank_fusion([])
        assert result == []

    def test_single_ranking_preserved(self):
        docs = [
            (Document(page_content="first", metadata={}), 0.9),
            (Document(page_content="second", metadata={}), 0.7),
        ]
        result = reciprocal_rank_fusion([docs])
        assert len(result) == 2
        assert result[0][0].page_content == "first"

    def test_duplicate_docs_get_boosted(self):
        """Documents appearing in multiple rankings should get higher RRF scores."""
        doc_a = Document(page_content="appears in both lists", metadata={})
        doc_b = Document(page_content="only in first list", metadata={})
        doc_c = Document(page_content="only in second list", metadata={})

        ranking1 = [(doc_a, 0.9), (doc_b, 0.5)]
        ranking2 = [(doc_a, 0.8), (doc_c, 0.6)]

        result = reciprocal_rank_fusion([ranking1, ranking2])
        # doc_a should be ranked first since it appears in both
        assert result[0][0].page_content == "appears in both lists"

    def test_three_way_fusion(self):
        """RRF should work with 3+ ranking lists."""
        doc = Document(page_content="common doc", metadata={})
        rankings = [
            [(doc, 0.9)],
            [(doc, 0.8)],
            [(doc, 0.7)],
        ]
        result = reciprocal_rank_fusion(rankings)
        assert len(result) == 1
        # Score should be sum of 3 RRF contributions
        assert result[0][1] > 1.0 / 61  # Higher than single ranking contribution


class TestSimpleRerank:
    """Tests for simple score-based reranking."""

    def test_returns_top_n(self):
        docs = [
            (Document(page_content="low", metadata={}), 0.3),
            (Document(page_content="high", metadata={}), 0.9),
            (Document(page_content="mid", metadata={}), 0.6),
        ]
        result = simple_rerank(docs, top_n=2)
        assert len(result) == 2
        assert result[0][0].page_content == "high"
        assert result[1][0].page_content == "mid"

    def test_empty_input(self):
        result = simple_rerank([], top_n=3)
        assert result == []

    def test_fewer_docs_than_requested(self):
        docs = [(Document(page_content="only one", metadata={}), 0.5)]
        result = simple_rerank(docs, top_n=5)
        assert len(result) == 1
