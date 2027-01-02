"""
Validate scientific analysis against the five-record
controlled Atorvastatin OpenFDA evidence sample.

This does not perform bulk retrieval.
"""

import json
import sys
from pathlib import Path

# Add the repository root to Python's import path.
REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT))

from faers.pilot_2025.scientific_analysis import analyse_reports


def main():
    pilot_dir = Path(__file__).resolve().parent

    raw_file = (
        pilot_dir
        / "controlled_test_20261231"
        / "raw"
        / "atorvastatin_page_0001.json"
    )

    if not raw_file.exists():
        raise FileNotFoundError(
            f"Controlled raw evidence not found: {raw_file}"
        )

    # Read the original evidence wrapper.
    wrapper = json.loads(raw_file.read_text(encoding="utf-8"))

    # Extract the embedded OpenFDA response.
    raw_response = wrapper.get("raw_response_text")

    if not raw_response:
        raise ValueError(
            "raw_response_text is missing from the evidence wrapper."
        )

    api_response = json.loads(raw_response)

    reports = api_response.get("results")

    if not isinstance(reports, list):
        raise ValueError(
            "OpenFDA response does not contain a valid results list."
        )

    if not reports:
        raise ValueError("No reports were found in the controlled sample.")

    # Run descriptive scientific analysis.
    analysis = analyse_reports(reports)

    output = {
        "validation_status": "COMPLETED",
        "source_file": str(raw_file),
        "controlled_records_loaded": len(reports),
        "api_report_total": (
            api_response.get("meta", {})
            .get("results", {})
            .get("total")
        ),
        "analysis": analysis,
        "limitations": [
            "This is a five-record controlled sample only.",
            "The results are not representative of the full 2025 dataset.",
            "Counts describe spontaneous reports, not incidence or risk.",
            "No causal relationship is established.",
            "Drug matching requires further scientific review.",
        ],
    }

    output_file = (
        pilot_dir / "scientific_analysis_validation_output.json"
    )

    output_file.write_text(
        json.dumps(output, indent=4),
        encoding="utf-8",
    )

    print("VALIDATION COMPLETED")
    print(f"Controlled records loaded: {len(reports)}")
    print(f"API matching total: {output['api_report_total']}")
    print(
        "Reports processed:",
        analysis["reports_processed"],
    )
    print(
        "Drug report counts:",
        analysis["drug_report_counts"],
    )
    print(
        "Drug role counts:",
        analysis["drug_role_counts"],
    )
    print(
        "Reaction counts:",
        analysis["reaction_counts"],
    )
    print(
        "Seriousness counts:",
        analysis["seriousness_counts"],
    )
    print(
        "Sex counts:",
        analysis["sex_counts"],
    )
    print(
        "Age group counts:",
        analysis["age_group_counts"],
    )
    print(f"Output saved to: {output_file}")


if __name__ == "__main__":
    main()