
import json
import pymupdf
import pytest

from ai_student_assistant.document_parser import (
    extract_text,
    extract_multiple,
    save_as_json,
    DocumentExtractionError
)


# Helper function to create sample PDF
def create_sample_pdf(file_path):

    document = pymupdf.open()

    page1 = document.new_page()
    page1.insert_text((50, 50), "This is page one.")

    page2 = document.new_page()
    page2.insert_text((50, 50), "This is page two.")

    document.save(file_path)
    document.close()


# Test 1: PDF extraction
def test_pdf_extraction(tmp_path):

    pdf_file = tmp_path / "sample.pdf"
    create_sample_pdf(pdf_file)

    result = extract_text(pdf_file)

    assert result["filename"] == "sample.pdf"
    assert result["file_type"] == "pdf"
    assert result["total_pages"] == 2
    assert result["status"] == "success"
    assert "This is page one." in result["pages"][0]["text"]
    assert "This is page two." in result["pages"][1]["text"]


# Test 2: TXT extraction
def test_txt_extraction(tmp_path):

    txt_file = tmp_path / "sample.txt"

    txt_file.write_text(
        "Hello! This is a sample text file.",
        encoding="utf-8"
    )

    result = extract_text(txt_file)

    assert result["filename"] == "sample.txt"
    assert result["file_type"] == "txt"
    assert result["total_pages"] == 1
    assert result["status"] == "success"


# Test 3: Empty file
def test_empty_file(tmp_path):

    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("", encoding="utf-8")

    result = extract_text(empty_file)

    assert result["status"] == "empty"
    assert result["pages"] == []


# Test 4: Invalid or missing file
def test_invalid_file():

    with pytest.raises(DocumentExtractionError):
        extract_text("missing.pdf")


# Test 5: Unsupported file format
def test_unsupported_file(tmp_path):

    file = tmp_path / "sample.docx"
    file.write_text("Sample content")

    with pytest.raises(DocumentExtractionError):
        extract_text(file)


# Test 6: Corrupted PDF
def test_corrupted_pdf(tmp_path):

    file = tmp_path / "corrupted.pdf"
    file.write_bytes(b"This is not a valid PDF")

    with pytest.raises(DocumentExtractionError):
        extract_text(file)


# Test 7: Multiple document extraction
def test_multiple_documents(tmp_path):

    pdf_file = tmp_path / "one.pdf"
    create_sample_pdf(pdf_file)

    txt_file = tmp_path / "two.txt"
    txt_file.write_text("Second document.", encoding="utf-8")

    results = extract_multiple([
        pdf_file,
        txt_file,
        tmp_path / "missing.txt"
    ])

    assert len(results) == 3
    assert results[0]["status"] == "success"
    assert results[1]["status"] == "success"
    assert results[2]["status"] == "error"


# Test 8: JSON output
def test_json_output(tmp_path):

    txt_file = tmp_path / "sample.txt"
    txt_file.write_text("Testing JSON output.", encoding="utf-8")

    result = extract_text(txt_file)

    output_file = tmp_path / "output.json"

    save_as_json(result, output_file)

    with open(output_file, "r", encoding="utf-8") as file:
        saved_data = json.load(file)

    assert saved_data["filename"] == "sample.txt"
    assert saved_data["status"] == "success"
