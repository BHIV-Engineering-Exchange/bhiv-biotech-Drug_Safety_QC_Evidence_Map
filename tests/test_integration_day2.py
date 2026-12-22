import json

import pytest

from integration.evidence_integration import integrate_evidence


def create_test_record(status, review_flag):
    return {
        "evidence_id": "TEST001",
        "source": "Test Source",
        "evidence_type": "ADVERSE EVENT REPORT",
        "drug_product_identifier": "Drug A",
        "observation": "Test observation",
        "date": "2026-08-01",
        "population_context": "Test population",
        "measurement_result": "Test result",
        "supporting_documentation": "Test documentation",
        "evidence_provenance": {
            "original_source": "Test Source",
            "original_evidence_id": "TEST001",
            "transformation_path": ["test"]
        },
        "evidence_quality": "Unknown",
        "validation_status": status,
        "limitations": "Synthetic test record",
        "reviewer_action": "Review required",
        "human_review_flag": review_flag
    }


@pytest.mark.parametrize(
    "status, review_flag, expected_reasons",
    [
        (
            "INCOMPLETE",
            False,
            ["EVIDENCE_STATUS_INCOMPLETE"]
        ),
        (
            "CONFLICTING",
            True,
            [
                "SOURCE_RECORD_REVIEW_FLAG",
                "EVIDENCE_STATUS_CONFLICTING"
            ]
        )
    ]
)
def test_status_specific_human_review(
    tmp_path,
    status,
    review_flag,
    expected_reasons
):
    record = create_test_record(status, review_flag)

    input_file = tmp_path / "evidence.json"

    input_file.write_text(
        json.dumps({
            "schema_name": "BHIV_Drug_Safety_Evidence",
            "schema_version": "1.0.0",
            "record_count": 1,
            "records": [record]
        }),
        encoding="utf-8"
    )

    result = integrate_evidence(
        input_file,
        "Drug A"
    )

    matching_reviews = [
        item
        for item in result["human_review_results"]
        if "TEST001" in item.get("evidence_ids", [])
    ]

    assert len(matching_reviews) == 1

    review = matching_reviews[0]

    assert review["human_review_required"] is True
    assert review["review_reasons"] == expected_reasons
    assert review["safety_confirmed"] is False
    assert review["causality_confirmed"] is False


def test_original_canonical_record_is_preserved(tmp_path):
    record = create_test_record("INCOMPLETE", False)

    input_file = tmp_path / "evidence.json"

    input_file.write_text(
        json.dumps({
            "schema_name": "BHIV_Drug_Safety_Evidence",
            "schema_version": "1.0.0",
            "record_count": 1,
            "records": [record]
        }),
        encoding="utf-8"
    )

    result = integrate_evidence(
        input_file,
        "Drug A"
    )

    assert result["records"][0] == record
    assert result["records"][0]["validation_status"] == "INCOMPLETE"
