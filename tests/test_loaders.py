"""Unit tests for document loaders."""

import pytest
from pathlib import Path
from langchain_core.documents import Document

from app.ingestion.loaders import (
    load_markdown,
    load_text,
    load_documents_from_directory,
    _split_by_headers,
)


class TestSplitByHeaders:
    """Tests for the markdown header splitter helper."""

    def test_no_headers_returns_whole_text(self):
        """Text with no headers should return as a single section."""
        text = "Just some text without any headers."
        sections = _split_by_headers(text)
        assert len(sections) == 1
        assert sections[0][1] == text

    def test_single_header_splits_correctly(self):
        """Text with one header should split into intro + section."""
        text = "Intro text.\n\n## Section One\n\nContent of section one."
        sections = _split_by_headers(text)
        assert len(sections) == 2
        assert sections[0][0] == "Introduction"
        assert "Intro text" in sections[0][1]
        assert sections[1][0] == "Section One"
        assert "Content of section one" in sections[1][1]

    def test_multiple_headers(self):
        """Multiple headers should produce corresponding sections."""
        text = "# Title\n\nIntro.\n\n## Part A\n\nContent A.\n\n## Part B\n\nContent B."
        sections = _split_by_headers(text)
        titles = [s[0] for s in sections]
        assert "Part A" in titles
        assert "Part B" in titles


class TestLoadMarkdown:
    """Tests for loading markdown files."""

    def test_load_markdown_file(self, tmp_path):
        """Should load a markdown file and split by sections."""
        md_file = tmp_path / "test.md"
        md_file.write_text("# Hello\n\nWorld\n\n## Section\n\nContent here.", encoding="utf-8")

        docs = load_markdown(md_file)
        assert len(docs) >= 1
        assert all(d.metadata["source"] == "test.md" for d in docs)
        assert all(d.metadata["source_type"] == "markdown" for d in docs)


class TestLoadText:
    """Tests for loading plain text files."""

    def test_load_text_file(self, tmp_path):
        """Should load a text file as a single document."""
        txt_file = tmp_path / "readme.txt"
        txt_file.write_text("Hello, this is a text file.", encoding="utf-8")

        docs = load_text(txt_file)
        assert len(docs) == 1
        assert docs[0].page_content == "Hello, this is a text file."
        assert docs[0].metadata["source"] == "readme.txt"
        assert docs[0].metadata["source_type"] == "text"


class TestLoadDirectory:
    """Tests for loading all files from a directory."""

    def test_empty_directory(self, tmp_path):
        """Empty directory should return empty list."""
        docs = load_documents_from_directory(tmp_path)
        assert docs == []

    def test_skips_unsupported_files(self, tmp_path):
        """Should skip files with unsupported extensions."""
        (tmp_path / "image.png").write_bytes(b"fake png")
        (tmp_path / "data.csv").write_text("a,b,c", encoding="utf-8")

        docs = load_documents_from_directory(tmp_path)
        assert docs == []

    def test_loads_supported_files(self, tmp_path):
        """Should load .txt and .md files from directory."""
        (tmp_path / "doc.txt").write_text("Text content", encoding="utf-8")
        (tmp_path / "guide.md").write_text("# Guide\n\nMarkdown content", encoding="utf-8")

        docs = load_documents_from_directory(tmp_path)
        assert len(docs) >= 2
        sources = {d.metadata["source"] for d in docs}
        assert "doc.txt" in sources
        assert "guide.md" in sources

    def test_nonexistent_directory(self):
        """Nonexistent directory should return empty list without error."""
        docs = load_documents_from_directory(Path("/nonexistent/path"))
        assert docs == []
