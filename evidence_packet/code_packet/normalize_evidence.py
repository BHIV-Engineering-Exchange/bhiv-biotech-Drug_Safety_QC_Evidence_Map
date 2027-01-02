import csv
import json
import argparse
import hashlib
from pathlib import Path
from datetime import datetime, timezone


VALID_EVIDENCE_QUALITIES = {
    "High",
    "Moderate",
    "Low",
    "Unknown"
}


VALIDATION_STATUSES = {
    "Validated",
    "Incomplete",
    "Unverified",
    "Conflicting",
    "Needs Review"
}


SOURCE_ORGANISATIONS = {
    "FAERS/AEMS": "FDA",
    "PubMed": "National Library of Medicine",
    "DailyMed": "National Library of Medicine",
    "ClinicalTrials.gov": "U.S. National Library of Medicine",
    "Laboratory QC": "Source organisation not specified",
    "Drug Quality Complaint": "Source organisation not specified",
    "Medication Error Report": "Source organisation not specified"
}
REQUIRED_CSV_COLUMNS = {
    "Evidence_ID",
    "Source",
    "Evidence_Type",
    "Drug_Product",
    "Observation",
    "Date",
    "Population_Context",
    "Measurement_Result",
    "Supporting_Documentation",
    "Evidence_Quality",
    "Validation_Status",
    "Limitations",
    "Reviewer_Action",
    "Human_Review_Required"
}


def calculate_file_sha256(file_path):
    """Calculate the SHA-256 hash of an input file."""

    sha256_hash = hashlib.sha256()

    with Path(file_path).open("rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256_hash.update(chunk)

    return sha256_hash.hexdigest()
def load_csv(csv_file):
    """Load the existing evidence CSV without modifying it."""

    path = Path(csv_file)

    if not path.exists():
        raise FileNotFoundError(
            f"CSV file not found: {csv_file}"
        )

    with path.open(
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(file)

        if reader.fieldnames is None:
            raise ValueError(
                "CSV file is empty or has no header row."
            )

        missing_columns = (
            REQUIRED_CSV_COLUMNS - set(reader.fieldnames)
        )

        if missing_columns:
            raise ValueError(
                "CSV is missing required columns: "
                + ", ".join(sorted(missing_columns))
            )

        return list(reader)


def parse_human_review_flag(value):
    """Strictly convert Yes/No CSV values into booleans."""

    if value is None:
        raise ValueError(
            "Human_Review_Required cannot be empty."
        )

    normalized_value = value.strip().lower()

    if normalized_value == "yes":
        return True

    if normalized_value == "no":
        return False

    raise ValueError(
        f"Invalid Human_Review_Required value: {value!r}. "
        "Expected Yes or No."
    )


def normalize_date(value):
    """Validate and preserve dates in YYYY-MM-DD format."""

    if not value or not value.strip():
        return ""

    normalized_value = value.strip()

    try:
        datetime.strptime(
            normalized_value,
            "%Y-%m-%d"
        )

        return normalized_value

    except ValueError:
        raise ValueError(
            f"Invalid date: {normalized_value!r}. "
            "Expected YYYY-MM-DD format."
        )


def get_source_organisation(source):
    """Map the original source while preserving synthetic labels."""

    source = source.strip()
    original_source = source.split(
        " (illustrative source label; synthetic demonstration data)",
        1
    )[0].strip()

    return SOURCE_ORGANISATIONS.get(
        original_source,
        "Source organisation not specified"
    )


def normalize_record(record, source_version="unknown"):
    """
    Convert one existing CSV record into the
    canonical Test 3 evidence structure.
    """

    evidence_id = record.get(
        "Evidence_ID",
        ""
    ).strip()

    source = record.get(
        "Source",
        ""
    ).strip()

    evidence_type = record.get(
        "Evidence_Type",
        ""
    ).strip()

    drug_product = record.get(
        "Drug_Product",
        ""
    ).strip()

    observation = record.get(
        "Observation",
        ""
    ).strip()

    date = normalize_date(
        record.get("Date", "")
    )

    population_context = record.get(
        "Population_Context",
        ""
    ).strip()

    measurement_result = record.get(
        "Measurement_Result",
        ""
    ).strip()

    supporting_documentation = record.get(
        "Supporting_Documentation",
        ""
    ).strip()

    evidence_quality = record.get(
        "Evidence_Quality",
        ""
    ).strip()

    validation_status = record.get(
        "Validation_Status",
        ""
    ).strip()

    limitations = record.get(
        "Limitations",
        ""
    ).strip()

    reviewer_action = record.get(
        "Reviewer_Action",
        ""
    ).strip()

    human_review_flag = parse_human_review_flag(
        record.get(
            "Human_Review_Required",
            ""
        )
    )

    normalized_record = {
        "evidence_id": evidence_id,

        "source": source,

        "source_organisation":
            get_source_organisation(source),

        "evidence_type":
            evidence_type,

        "drug_product_identifier":
            drug_product,

        "observation":
            observation,

        "date":
            date,

        "population_context":
            population_context,

        "measurement_result":
            measurement_result,

        "supporting_documentation":
            supporting_documentation,

        "evidence_provenance": {
            "original_source":
                source,

            "original_evidence_id":
                evidence_id,

            "ingestion_timestamp":
                datetime.now(
                    timezone.utc
                ).isoformat(),

            "source_version":
                source_version,

            "transformation_path": [
                "existing_csv",
                "field_mapping",
                "canonical_normalization"
            ]
        },

        "evidence_quality":
            evidence_quality
            if evidence_quality
            in VALID_EVIDENCE_QUALITIES
            else "Unknown",

        "validation_status":
            validation_status
            if validation_status
            in VALIDATION_STATUSES
            else "Unverified",

        "limitations":
            limitations,

        "reviewer_action":
            reviewer_action,

        "human_review_flag":
            human_review_flag,

        "interpretation":
            ""
    }

    return normalized_record


def normalize_records(records, source_version="unknown"):
    """Normalize all evidence records."""

    return [
        normalize_record(record, source_version)
        for record in records
    ]


def save_json(records, output_file):
    """Save normalized records as JSON."""

    output_path = Path(output_file)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output = {
        "schema_name":
            "BHIV_Drug_Safety_Evidence",

        "schema_version":
            "1.0.0",

        "record_count":
            len(records),

        "records":
            records
    }

    with output_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            output,
            file,
            indent=4,
            ensure_ascii=False
        )


def main():

    parser = argparse.ArgumentParser(
        description=
        "Normalize existing Drug Safety evidence "
        "into the Test 3 canonical schema."
    )

    parser.add_argument(
        "--input",
        required=True,
        help=
        "Path to the existing evidence CSV."
    )

    parser.add_argument(
        "--output",
        required=True,
        help=
        "Path for the normalized JSON output."
    )

    args = parser.parse_args()

    try:

        records = load_csv(
            args.input
        )

        input_path = Path(args.input)

        source_version = (
            f"{input_path.name}|sha256:"
            f"{calculate_file_sha256(input_path)}"
        )

        normalized_records = normalize_records(
            records,
            source_version
        )

        save_json(
            normalized_records,
            args.output
        )

        print(
            "Normalization completed successfully."
        )

        print(
            f"Input records: {len(records)}"
        )

        print(
            f"Normalized records: "
            f"{len(normalized_records)}"
        )

        print(
            f"Output file: {args.output}"
        )

    except FileNotFoundError as error:

        print(
            f"ERROR: {error}"
        )


if __name__ == "__main__":
    main()



