"""Document loaders for multiple file types and URLs.

Supports: PDF, Markdown, Plain Text, DOCX files, and web page scraping.
Each loader extracts clean text and preserves metadata (source, section headers).
"""

import re
from pathlib import Path
from typing import Optional

import requests
from bs4 import BeautifulSoup
from langchain_core.documents import Document

from app.logging_config import get_logger

logger = get_logger(__name__)


# ---------------------------------------------------------------------------
# File Loaders
# ---------------------------------------------------------------------------


def load_pdf(file_path: Path) -> list[Document]:
    """Load a PDF file and return one Document per page with metadata."""
    from pypdf import PdfReader

    reader = PdfReader(str(file_path))
    documents = []

    for i, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        if text.strip():
            documents.append(
                Document(
                    page_content=text,
                    metadata={
                        "source": file_path.name,
                        "source_type": "pdf",
                        "page_number": i + 1,
                        "section_title": _extract_first_heading(text),
                    },
                )
            )

    logger.info("loaded_pdf", file=file_path.name, pages=len(documents))
    return documents


def load_markdown(file_path: Path) -> list[Document]:
    """Load a Markdown file, splitting by top-level headers into sections."""
    text = file_path.read_text(encoding="utf-8")
    sections = _split_by_headers(text)
    documents = []

    for section_title, section_content in sections:
        if section_content.strip():
            documents.append(
                Document(
                    page_content=section_content,
                    metadata={
                        "source": file_path.name,
                        "source_type": "markdown",
                        "section_title": section_title,
                    },
                )
            )

    logger.info("loaded_markdown", file=file_path.name, sections=len(documents))
    return documents


def load_text(file_path: Path) -> list[Document]:
    """Load a plain text file as a single Document."""
    text = file_path.read_text(encoding="utf-8")
    documents = [
        Document(
            page_content=text,
            metadata={
                "source": file_path.name,
                "source_type": "text",
                "section_title": file_path.stem,
            },
        )
    ]

    logger.info("loaded_text", file=file_path.name, chars=len(text))
    return documents


def load_docx(file_path: Path) -> list[Document]:
    """Load a DOCX file, preserving paragraph structure."""
    from docx import Document as DocxDocument

    doc = DocxDocument(str(file_path))
    current_section = file_path.stem
    documents = []
    section_text: list[str] = []

    for para in doc.paragraphs:
        # Detect headings to split into sections
        if para.style and para.style.name and para.style.name.startswith("Heading"):
            # Save previous section
            if section_text:
                content = "\n".join(section_text)
                if content.strip():
                    documents.append(
                        Document(
                            page_content=content,
                            metadata={
                                "source": file_path.name,
                                "source_type": "docx",
                                "section_title": current_section,
                            },
                        )
                    )
            current_section = para.text or file_path.stem
            section_text = []
        else:
            if para.text.strip():
                section_text.append(para.text)

    # Don't forget the last section
    if section_text:
        content = "\n".join(section_text)
        if content.strip():
            documents.append(
                Document(
                    page_content=content,
                    metadata={
                        "source": file_path.name,
                        "source_type": "docx",
                        "section_title": current_section,
                    },
                )
            )

    logger.info("loaded_docx", file=file_path.name, sections=len(documents))
    return documents


# ---------------------------------------------------------------------------
# URL Scraper
# ---------------------------------------------------------------------------


def load_url(url: str) -> list[Document]:
    """Scrape a URL, clean boilerplate HTML, return clean text sections."""
    try:
        response = requests.get(
            url,
            timeout=30,
            headers={"User-Agent": "RAG-Support-Assistant/1.0 (Documentation Scraper)"},
        )
        response.raise_for_status()
    except requests.RequestException as e:
        logger.error("url_fetch_failed", url=url, error=str(e))
        return []

    soup = BeautifulSoup(response.text, "lxml")

    # Remove navigation, footer, sidebar, script, style elements (boilerplate)
    for tag in soup.find_all(["nav", "footer", "aside", "script", "style", "header"]):
        tag.decompose()

    # Try to find main content area
    main_content = soup.find("main") or soup.find("article") or soup.find("body")
    if main_content is None:
        logger.warning("no_content_found", url=url)
        return []

    # Extract sections by headings
    documents = []
    current_section = _extract_page_title(soup) or url
    current_text: list[str] = []

    for element in main_content.find_all(
        ["h1", "h2", "h3", "h4", "p", "li", "pre", "code", "td"]
    ):
        if element.name in ["h1", "h2", "h3", "h4"]:
            # Save accumulated text as a section
            if current_text:
                content = "\n".join(current_text)
                if content.strip():
                    documents.append(
                        Document(
                            page_content=content,
                            metadata={
                                "source": url,
                                "source_type": "url",
                                "section_title": current_section,
                            },
                        )
                    )
            current_section = element.get_text(strip=True)
            current_text = []
        else:
            text = element.get_text(strip=True)
            if text:
                current_text.append(text)

    # Capture remaining text
    if current_text:
        content = "\n".join(current_text)
        if content.strip():
            documents.append(
                Document(
                    page_content=content,
                    metadata={
                        "source": url,
                        "source_type": "url",
                        "section_title": current_section,
                    },
                )
            )

    logger.info("loaded_url", url=url, sections=len(documents))
    return documents


# ---------------------------------------------------------------------------
# Batch Loaders
# ---------------------------------------------------------------------------

LOADER_MAP = {
    ".pdf": load_pdf,
    ".md": load_markdown,
    ".txt": load_text,
    ".docx": load_docx,
}


def load_documents_from_directory(directory: Path) -> list[Document]:
    """Load all supported documents from a directory (non-recursive by default)."""
    if not directory.exists():
        logger.warning("directory_not_found", path=str(directory))
        return []

    documents = []
    for file_path in sorted(directory.iterdir()):
        if file_path.is_file() and file_path.suffix.lower() in LOADER_MAP:
            loader_fn = LOADER_MAP[file_path.suffix.lower()]
            try:
                docs = loader_fn(file_path)
                documents.extend(docs)
            except Exception as e:
                logger.error("file_load_error", file=file_path.name, error=str(e))

    logger.info(
        "directory_load_complete",
        directory=str(directory),
        total_documents=len(documents),
    )
    return documents


def load_documents_from_urls(urls: list[str]) -> list[Document]:
    """Load and scrape a list of documentation URLs."""
    documents = []
    for url in urls:
        try:
            docs = load_url(url)
            documents.extend(docs)
        except Exception as e:
            logger.error("url_load_error", url=url, error=str(e))

    logger.info(
        "urls_load_complete", total_urls=len(urls), total_documents=len(documents)
    )
    return documents


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _split_by_headers(text: str) -> list[tuple[str, str]]:
    """Split markdown text by ## or # headers into (title, content) pairs."""
    # Pattern matches lines starting with 1-4 # characters
    header_pattern = re.compile(r"^(#{1,4})\s+(.+)$", re.MULTILINE)
    sections: list[tuple[str, str]] = []
    last_pos = 0
    last_title = "Introduction"

    for match in header_pattern.finditer(text):
        # Capture text before this header as previous section content
        content = text[last_pos : match.start()]
        if content.strip():
            sections.append((last_title, content.strip()))
        last_title = match.group(2).strip()
        last_pos = match.end()

    # Capture remaining text
    remaining = text[last_pos:]
    if remaining.strip():
        sections.append((last_title, remaining.strip()))

    return sections if sections else [("Document", text)]


def _extract_first_heading(text: str) -> str:
    """Extract the first line that looks like a heading from text."""
    for line in text.split("\n"):
        stripped = line.strip()
        if stripped and len(stripped) < 200:
            return stripped
    return "Untitled"


def _extract_page_title(soup: BeautifulSoup) -> Optional[str]:
    """Extract page title from HTML."""
    title_tag = soup.find("title")
    if title_tag:
        return title_tag.get_text(strip=True)
    h1 = soup.find("h1")
    if h1:
        return h1.get_text(strip=True)
    return None
