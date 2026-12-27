
import json
from pathlib import Path

import pymupdf


class DocumentExtractionError(Exception):
    """Custom exception for document extraction errors."""


def extract_text(file_path):
    """
    Extract text from PDF and TXT files.

    Returns structured data containing filename,
    file type, metadata, page numbers and extracted text.
    """

    path = Path(file_path)

    # Check whether file exists
    if not path.exists() or not path.is_file():
        raise DocumentExtractionError(
            f"File does not exist: {path}"
        )

    extension = path.suffix.lower()

    # Validate file format
    if extension not in [".pdf", ".txt"]:
        raise DocumentExtractionError(
            f"Unsupported file type: {extension}"
        )

    # Handle empty files
    if path.stat().st_size == 0:
        return {
            "filename": path.name,
            "file_type": extension[1:],
            "total_pages": 0,
            "metadata": {},
            "pages": [],
            "status": "empty"
        }

    pages = []
    metadata = {}

    try:

        # PDF extraction using PyMuPDF
        if extension == ".pdf":

            with pymupdf.open(path) as document:

                metadata = document.metadata or {}

                for page_number, page in enumerate(
                    document, start=1
                ):

                    extracted_text = page.get_text("text")

                    pages.append({
                        "page_number": page_number,
                        "text": extracted_text.strip()
                    })

        # TXT extraction using pathlib
        elif extension == ".txt":

            extracted_text = path.read_text(
                encoding="utf-8-sig"
            )

            pages.append({
                "page_number": 1,
                "text": extracted_text.strip()
            })

    except (
        pymupdf.FileDataError,
        RuntimeError,
        OSError,
        UnicodeDecodeError,
        ValueError
    ) as error:

        raise DocumentExtractionError(
            f"Failed to process {path.name}: {error}"
        ) from error

    # Determine extraction status
    status = (
        "success"
        if any(page["text"] for page in pages)
        else "empty"
    )

    # Return structured JSON-compatible dictionary
    return {
        "filename": path.name,
        "file_type": extension[1:],
        "total_pages": len(pages),
        "metadata": metadata,
        "pages": pages,
        "status": status
    }


def extract_multiple(file_paths):
    """
    Extract text from multiple documents.
    Continues processing even if one document fails.
    """

    results = []

    for file_path in file_paths:

        try:
            results.append(extract_text(file_path))

        except DocumentExtractionError as error:

            results.append({
                "filename": Path(file_path).name,
                "status": "error",
                "error": str(error)
            })

    return results


def save_as_json(data, output_path):
    """Save extracted document data into a JSON file."""

    with open(output_path, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"JSON output saved to: {output_path}")

