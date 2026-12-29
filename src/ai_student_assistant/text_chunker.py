
import re
from typing import Any

from langchain_text_splitters import RecursiveCharacterTextSplitter


def clean_text(text: str) -> str:
    """
    Clean extracted document text without removing meaningful
    paragraph boundaries.
    """
    if not isinstance(text, str):
        raise TypeError("Text must be a string.")

    # Remove null characters sometimes found in extracted PDF text.
    text = text.replace("\x00", "")

    # Normalize line endings.
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove unnecessary spaces and tabs within lines.
    text = re.sub(r"[ \t]+", " ", text)

    # Remove spaces around newlines.
    text = re.sub(r" *\n *", "\n", text)

    # Keep paragraph breaks, but remove excessive blank lines.
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def chunk_extracted_documents(
    documents: list[dict[str, Any]],
    chunk_size: int = 1000,
    chunk_overlap: int = 200,
) -> list[dict[str, Any]]:
    """
    Clean and split extracted documents page by page.

    Expected input:
    [
        {
            "filename": "notes.txt",
            "pages": [
                {"page_number": 1, "text": "Extracted text..."}
            ]
        }
    ]

    Returns structured chunks with source metadata.
    """
    if chunk_size <= 0:
        raise ValueError("chunk_size must be greater than zero.")

    if chunk_overlap < 0:
        raise ValueError("chunk_overlap cannot be negative.")

    if chunk_overlap >= chunk_size:
        raise ValueError("chunk_overlap must be smaller than chunk_size.")

    if not isinstance(documents, list):
        raise TypeError("documents must be a list.")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        length_function=len,
    )

    all_chunks = []

    for document in documents:
        filename = document.get("filename", "unknown")

        for page_index, page in enumerate(document.get("pages", [])):
            page_text = clean_text(page.get("text", ""))

            if not page_text:
                continue

            page_number = page.get("page_number", page_index + 1)

            text_chunks = splitter.split_text(page_text)

            for chunk_index, chunk in enumerate(text_chunks):
                all_chunks.append(
                    {
                        "chunk_id": (
                            f"{filename}_page_{page_number}_"
                            f"chunk_{chunk_index + 1}"
                        ),
                        "text": chunk,
                        "metadata": {
                            "filename": filename,
                            "page_number": page_number,
                            "chunk_index": chunk_index + 1,
                            "chunk_size": chunk_size,
                            "chunk_overlap": chunk_overlap,
                        },
                    }
                )

    return all_chunks
