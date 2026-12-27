import sys
from pathlib import Path

from ai_student_assistant.document_parser import (
    extract_multiple,
    save_as_json
)

if len(sys.argv) < 2:
    print("Please provide PDF or TXT file paths.")
    sys.exit(1)

file_paths = [Path(path) for path in sys.argv[1:]]

print("\nProcessing documents...")

results = extract_multiple(file_paths)

output_path = Path("extracted_results.json")
save_as_json(results, output_path)

print("\nMultiple Document Extraction Results")

for result in results:
    print(f"{result['filename']} : {result['status']}")

print(f"\nJSON saved to: {output_path.resolve()}")
