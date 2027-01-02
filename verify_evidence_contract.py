import json
import re
from pathlib import Path

schema = json.loads(
    Path("schema/canonical_schema.json").read_text(encoding="utf-8")
)

required = schema["required_fields"]
provenance_required = schema["fields"]["evidence_provenance"]["required_fields"]
quality_values = schema["fields"]["evidence_quality"]["allowed_values"]
status_values = schema["fields"]["validation_status"]["allowed_values"]

files = [
    "evidence_packet/outputs/normalized_evidence_input.json",
    "evidence_packet/outputs/integrated_evidence_output.json"
]

print("MANDATORY TOP-LEVEL FIELDS:", len(required))

for filename in files:
    data = json.loads(Path(filename).read_text(encoding="utf-8"))
    records = data.get("records", [])
    errors = 0

    print("\nFILE:", filename)
    print("RECORDS:", len(records))

    for number, record in enumerate(records, 1):
        missing = [field for field in required if field not in record]
        provenance = record.get("evidence_provenance", {})
        missing_provenance = [
            field for field in provenance_required if field not in provenance
        ]

        invalid = []

        if record.get("evidence_quality") not in quality_values:
            invalid.append("evidence_quality")

        if record.get("validation_status") not in status_values:
            invalid.append("validation_status")

        if not isinstance(record.get("human_review_flag"), bool):
            invalid.append("human_review_flag")

        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(record.get("date", ""))):
            invalid.append("date_format")

        if missing or missing_provenance or invalid:
            errors += 1
            print("RECORD:", number)
            print("Missing fields:", missing)
            print("Missing provenance:", missing_provenance)
            print("Invalid values:", invalid)

    if records and errors == 0:
        print("RESULT: PASS")
    else:
        print("RESULT: CHECK REQUIRED")
