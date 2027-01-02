import pytest

from faers.pilot_2025.quality_checks import (
    audit_reports,
    audit_page_metadata,
    run_quality_audit
)


def test_valid_reports_have_no_review_flags():
    reports = [
        {"safetyreportid": "1001", "safetyreportversion": "1"},
        {"safetyreportid": "1002", "safetyreportversion": "2"}
    ]

    result = audit_reports(reports)

    assert result["records_examined"] == 2
    assert result["missing_report_id_count"] == 0
    assert result["missing_report_version_count"] == 0
    assert result["repeated_report_id_count"] == 0
    assert result["human_review_required_count"] == 0


def test_missing_report_id_is_flagged():
    reports = [
        {"safetyreportversion": "1"}
    ]

    result = audit_reports(reports)

    assert result["missing_report_id_count"] == 1
    assert result["human_review_required_count"] == 1


def test_missing_report_version_is_flagged():
    reports = [
        {"safetyreportid": "1001"}
    ]

    result = audit_reports(reports)

    assert result["missing_report_version_count"] == 1
    assert result["human_review_required_count"] == 1


def test_repeated_ids_are_detected_without_deletion():
    reports = [
        {"safetyreportid": "1001", "safetyreportversion": "1"},
        {"safetyreportid": "1002", "safetyreportversion": "1"},
        {"safetyreportid": "1001", "safetyreportversion": "2"}
    ]

    result = audit_reports(reports)

    assert result["repeated_report_id_count"] == 1
    assert result["repeated_report_ids"] == {"1001": 2}
    assert result["records_examined"] == 3
    assert result["automatic_deletion_performed"] is False
    assert result["automatic_merging_performed"] is False


def test_duplicate_reference_is_flagged():
    reports = [
        {
            "safetyreportid": "1001",
            "safetyreportversion": "1",
            "reportduplicate": {
                "duplicatesource": "FDA",
                "duplicatenumb": "2001"
            }
        }
    ]

    result = audit_reports(reports)

    assert result["duplicate_reference_count"] == 1
    assert result["human_review_required_count"] == 1


def test_invalid_report_input_is_rejected():
    with pytest.raises(ValueError):
        audit_reports("not a list")


def test_page_metadata_consistent():
    pages = [
        {
            "records_retrieved": 500,
            "requested_limit": 500,
            "total_matching_records": 1000,
            "api_last_updated": "2026-12-30"
        },
        {
            "records_retrieved": 500,
            "requested_limit": 500,
            "total_matching_records": 1000,
            "api_last_updated": "2026-12-30"
        }
    ]

    result = audit_page_metadata(pages, expected_total=1000)

    assert result["records_retrieved"] == 1000
    assert result["count_matches_expected"] is True
    assert result["warnings"] == []


def test_short_page_is_flagged():
    pages = [
        {
            "records_retrieved": 450,
            "requested_limit": 500,
            "total_matching_records": 1000,
            "api_last_updated": "2026-12-30"
        }
    ]

    result = audit_page_metadata(pages, expected_total=1000)

    assert "PAGE_RECORD_COUNT_MISMATCH" in result["warnings"]
    assert "RETRIEVED_COUNT_DOES_NOT_MATCH_EXPECTED_TOTAL" in result["warnings"]


def test_changed_api_total_is_flagged():
    pages = [
        {
            "records_retrieved": 500,
            "requested_limit": 500,
            "total_matching_records": 1000,
            "api_last_updated": "2026-12-30"
        },
        {
            "records_retrieved": 500,
            "requested_limit": 500,
            "total_matching_records": 1100,
            "api_last_updated": "2026-12-30"
        }
    ]

    result = audit_page_metadata(pages)

    assert "INCONSISTENT_API_TOTALS" in result["warnings"]


def test_changed_api_update_date_is_flagged():
    pages = [
        {
            "records_retrieved": 500,
            "requested_limit": 500,
            "total_matching_records": 1000,
            "api_last_updated": "2026-12-30"
        },
        {
            "records_retrieved": 500,
            "requested_limit": 500,
            "total_matching_records": 1000,
            "api_last_updated": "2026-12-31"
        }
    ]

    result = audit_page_metadata(pages)

    assert "INCONSISTENT_API_UPDATE_DATES" in result["warnings"]


def test_combined_audit_preserves_scientific_boundaries():
    reports = [
        {"safetyreportid": "1001", "safetyreportversion": "1"},
        {"safetyreportid": "1001", "safetyreportversion": "2"}
    ]

    pages = [
        {
            "records_retrieved": 2,
            "requested_limit": 2,
            "total_matching_records": 2,
            "api_last_updated": "2026-12-30"
        }
    ]

    result = run_quality_audit(
        reports,
        pages,
        expected_total=2
    )

    assert result["overall_review_required"] is True
    assert result["clinical_decision_made"] is False
    assert result["causality_confirmed"] is False
    assert result["report_quality"]["records_examined"] == 2
