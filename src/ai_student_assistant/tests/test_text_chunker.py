
import pytest

from ai_student_assistant.text_chunker import (
    clean_text,
    chunk_extracted_documents,
)


@pytest.fixture
def sample_documents():
    return [
        {
            "filename": "notes.txt",
            "pages": [
                {
                    "page_number": 1,
                    "text": (
                        "Python is a programming language. " * 40
                    ),
                },
                {
                    "page_number": 2,
                    "text": (
                        "Python supports object-oriented programming. " * 30
                    ),
                },
            ],
        },
        {
            "filename": "resume.pdf",
            "pages": [
                {
                    "page_number": 1,
                    "text": (
                        "Education and technical skills. " * 35
                    ),
                }
            ],
        },
    ]


def test_clean_text():
    text = "  Hello    world. \r\n\r\n\r\n Python  "
    cleaned = clean_text(text)

    assert cleaned == "Hello world.\n\nPython"


def test_chunking_returns_chunks(sample_documents):
    chunks = chunk_extracted_documents(
        sample_documents,
        chunk_size=200,
        chunk_overlap=40,
    )

    assert len(chunks) > 0
    assert all("text" in chunk for chunk in chunks)
    assert all("metadata" in chunk for chunk in chunks)


def test_metadata_is_preserved(sample_documents):
    chunks = chunk_extracted_documents(sample_documents)

    filenames = {
        chunk["metadata"]["filename"] for chunk in chunks
    }

    assert "notes.txt" in filenames
    assert "resume.pdf" in filenames

    for chunk in chunks:
        assert "page_number" in chunk["metadata"]


def test_page_numbers_are_preserved(sample_documents):
    chunks = chunk_extracted_documents(sample_documents)

    notes_page_numbers = {
        chunk["metadata"]["page_number"]
        for chunk in chunks
        if chunk["metadata"]["filename"] == "notes.txt"
    }

    assert notes_page_numbers == {1, 2}


def test_different_chunk_sizes(sample_documents):
    small_chunks = chunk_extracted_documents(
        sample_documents,
        chunk_size=200,
        chunk_overlap=40,
    )

    large_chunks = chunk_extracted_documents(
        sample_documents,
        chunk_size=500,
        chunk_overlap=100,
    )

    assert len(small_chunks) > len(large_chunks)


def test_empty_text_is_skipped():
    documents = [
        {
            "filename": "empty.txt",
            "pages": [{"page_number": 1, "text": "   "}],
        }
    ]

    assert chunk_extracted_documents(documents) == []


def test_invalid_chunk_overlap(sample_documents):
    with pytest.raises(ValueError):
        chunk_extracted_documents(
            sample_documents,
            chunk_size=100,
            chunk_overlap=100,
        )


def test_invalid_chunk_size(sample_documents):
    with pytest.raises(ValueError):
        chunk_extracted_documents(
            sample_documents,
            chunk_size=0,
            chunk_overlap=0,
        )
