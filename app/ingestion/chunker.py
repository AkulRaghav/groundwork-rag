"""Text chunking logic using recursive character splitting.

Why ~800 characters with ~100 character overlap?
-------------------------------------------------
- **Chunk size (~800 chars ≈ ~200 tokens):** This balances providing enough context for the
  LLM to understand a passage while keeping chunks small enough that vector similarity search
  remains precise. Too large chunks dilute relevance; too small chunks lose context.

- **Overlap (~100 chars ≈ ~25 tokens):** Overlapping ensures that sentences or ideas that
  span chunk boundaries aren't lost. Without overlap, a relevant sentence could be split
  across two chunks, making neither chunk individually retrievable for that concept.

- **Recursive splitting:** The RecursiveCharacterTextSplitter tries to split on natural
  boundaries (paragraphs > sentences > words) before falling back to character-level splits,
  preserving semantic coherence within each chunk.
"""

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.config import settings
from app.logging_config import get_logger

logger = get_logger(__name__)


def chunk_documents(documents: list[Document]) -> list[Document]:
    """Split documents into smaller chunks with metadata preserved and chunk_index added.

    Args:
        documents: List of Documents from loaders (each may represent a page or section).

    Returns:
        List of chunked Documents with original metadata plus chunk_index.
    """
    if not documents:
        logger.warning("chunk_documents_called_with_empty_list")
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
        length_function=len,
        # Split hierarchy: try double newlines first (paragraphs), then single newlines,
        # then sentences, then words, then characters as last resort.
        separators=["\n\n", "\n", ". ", " ", ""],
        is_separator_regex=False,
    )

    chunked_documents: list[Document] = []

    for doc in documents:
        # Split the document content
        chunks = splitter.split_text(doc.page_content)

        for i, chunk_text in enumerate(chunks):
            # Preserve original metadata and add chunk_index
            metadata = {**doc.metadata, "chunk_index": i}
            chunked_documents.append(
                Document(
                    page_content=chunk_text,
                    metadata=metadata,
                )
            )

    logger.info(
        "chunking_complete",
        input_documents=len(documents),
        output_chunks=len(chunked_documents),
        chunk_size=settings.chunk_size,
        chunk_overlap=settings.chunk_overlap,
    )

    return chunked_documents
