"""Unit tests for the chunking logic."""

from langchain_core.documents import Document

from app.ingestion.chunker import chunk_documents


class TestChunkDocuments:
    """Tests for the chunk_documents function."""

    def test_empty_input_returns_empty_list(self):
        """Empty document list should return empty chunk list."""
        result = chunk_documents([])
        assert result == []

    def test_short_document_produces_single_chunk(self):
        """A document shorter than chunk_size should produce exactly one chunk."""
        doc = Document(
            page_content="This is a short document.",
            metadata={"source": "test.txt", "section_title": "Test"},
        )
        chunks = chunk_documents([doc])
        assert len(chunks) == 1
        assert chunks[0].page_content == "This is a short document."

    def test_long_document_produces_multiple_chunks(self):
        """A document longer than chunk_size should be split into multiple chunks."""
        # Create a document that's definitely longer than 800 chars
        long_text = (
            "This is a sentence that is about fifty characters. " * 30
        )  # ~1500 chars
        doc = Document(
            page_content=long_text,
            metadata={"source": "long.txt", "section_title": "Long Section"},
        )
        chunks = chunk_documents([doc])
        assert len(chunks) > 1

    def test_metadata_preserved_in_chunks(self):
        """Original metadata should be preserved in all chunks."""
        doc = Document(
            page_content="A " * 500,  # Will produce multiple chunks
            metadata={
                "source": "meta.txt",
                "source_type": "text",
                "section_title": "Meta Test",
            },
        )
        chunks = chunk_documents([doc])

        for chunk in chunks:
            assert chunk.metadata["source"] == "meta.txt"
            assert chunk.metadata["source_type"] == "text"
            assert chunk.metadata["section_title"] == "Meta Test"

    def test_chunk_index_added(self):
        """Each chunk should have a sequential chunk_index in metadata."""
        long_text = "Word " * 300  # Long enough for multiple chunks
        doc = Document(
            page_content=long_text,
            metadata={"source": "index.txt", "section_title": "Index Test"},
        )
        chunks = chunk_documents([doc])

        for i, chunk in enumerate(chunks):
            assert chunk.metadata["chunk_index"] == i

    def test_no_empty_chunks_produced(self):
        """Chunking should not produce any chunks with empty content."""
        doc = Document(
            page_content="Real content here.\n\n\n\n\nMore content after gaps.",
            metadata={"source": "gaps.txt", "section_title": "Gaps"},
        )
        chunks = chunk_documents([doc])

        for chunk in chunks:
            assert chunk.page_content.strip() != ""

    def test_multiple_documents_chunked_independently(self):
        """Multiple input documents should each be chunked, chunk_index resets per document."""
        doc1 = Document(
            page_content="First document content.",
            metadata={"source": "doc1.txt", "section_title": "Doc 1"},
        )
        doc2 = Document(
            page_content="Second document content.",
            metadata={"source": "doc2.txt", "section_title": "Doc 2"},
        )
        chunks = chunk_documents([doc1, doc2])

        # Both should start at chunk_index 0
        doc1_chunks = [c for c in chunks if c.metadata["source"] == "doc1.txt"]
        doc2_chunks = [c for c in chunks if c.metadata["source"] == "doc2.txt"]

        assert doc1_chunks[0].metadata["chunk_index"] == 0
        assert doc2_chunks[0].metadata["chunk_index"] == 0

    def test_chunk_size_approximately_respected(self):
        """Chunks should not greatly exceed the configured chunk size."""
        # Use a very long document
        long_text = "This is a fairly typical sentence in documentation. " * 100
        doc = Document(
            page_content=long_text,
            metadata={"source": "size.txt", "section_title": "Size Test"},
        )
        chunks = chunk_documents([doc])

        from app.config import settings

        # Allow some tolerance since splitter tries to split on natural boundaries
        max_allowed = settings.chunk_size + 100
        for chunk in chunks:
            assert len(chunk.page_content) <= max_allowed, (
                f"Chunk too large: {len(chunk.page_content)} > {max_allowed}"
            )
