from pathlib import Path
import pymupdf

from ai_student_assistant.document_parser import (
    extract_multiple,
    save_as_json
)

# Create sample documents folder
folder = Path("sample_documents")
folder.mkdir(exist_ok=True)

# Create sample PDF
pdf = pymupdf.open()

page1 = pdf.new_page()
page1.insert_text((50, 50), "Resume - Garima")

page2 = pdf.new_page()
page2.insert_text((50, 50), "Skills: Python, Java, C++")

pdf.save(folder / "resume.pdf")
pdf.close()

# Create sample TXT
(folder / "notes.txt").write_text(
    "These are sample notes for document extraction.",
    encoding="utf-8"
)

# Extract documents
results = extract_multiple([
    folder / "resume.pdf",
    folder / "notes.txt"
])

# Generate JSON
save_as_json(results, "extracted_results.json")

print("\nExtraction completed!")

for result in results:
    print(result["filename"], ":", result["status"])
