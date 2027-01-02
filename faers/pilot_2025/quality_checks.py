"""
FAERS 2025 Pilot Data Quality Checks

Audits retrieved reports and page metadata.
Uses existing FAERS version-handling logic.

No records are automatically deleted or merged.
"""

from collections import Counter

from faers.version_handling import (
    extract_report_metadata,
    inspect_report_versions
)


def audit_reports(reports):
    """Audit all reports for one medicine across all retrieved pages."""

    if not isinstance(reports, list):
        raise ValueError("Reports must be provided as a list.")

    if not all(isinstance(report, dict) for report in reports):
        raise ValueError("Every report must be a dictionary.")

    version_metadata = inspect_report_versions(reports)

    report_ids = [
        metadata["report_id"]
        for metadata in version_metadata
        if metadata["report_id"]
    ]

    report_id_counts = Counter(report_ids)

    repeated_ids = {
        report_id: count
        for report_id, count in report_id_counts.items()
        if count > 1
    }

    missing_id_count = sum(
        metadata["report_id"] is None
        for metadata in version_metadata
    )

    missing_version_count = sum(
        metadata["report_version"] is None
        for metadata in version_metadata
    )

    duplicate_reference_count = sum(
        "POTENTIAL_DUPLICATE_CASE_REFERENCE"
        in metadata["review_flags"]
        for metadata in version_metadata
    )

    review_required_count = sum(
        metadata["review_required"]
        for metadata in version_metadata
    )

    return {
        "records_examined": len(reports),
        "records_with_report_ids": len(report_ids),
        "missing_report_id_count": missing_id_count,
        "missing_report_version_count": missing_version_count,
        "repeated_report_id_count": sum(
            count - 1 for count in repeated_ids.values()
        ),
        "repeated_report_ids": repeated_ids,
        "duplicate_reference_count": duplicate_reference_count,
        "human_review_required_count": review_required_count,
        "version_metadata": version_metadata,
        "automatic_deletion_performed": False,
        "automatic_merging_performed": False
    }


def audit_page_metadata(pages, expected_total=None):
    """Check page-level retrieval counts and source consistency."""

    if not isinstance(pages, list):
        raise ValueError("Pages must be provided as a list.")

    warnings = []

    actual_records = sum(
        page.get("records_retrieved", 0)
        for page in pages
    )

    totals = {
        page.get("total_matching_records")
        for page in pages
    }

    update_dates = {
        page.get("api_last_updated")
        for page in pages
    }

    if len(totals) > 1:
        warnings.append("INCONSISTENT_API_TOTALS")

    if len(update_dates) > 1:
        warnings.append("INCONSISTENT_API_UPDATE_DATES")

    if expected_total is not None and actual_records != expected_total:
        warnings.append("RETRIEVED_COUNT_DOES_NOT_MATCH_EXPECTED_TOTAL")

    if any(
        page.get("records_retrieved", 0)
        != page.get("requested_limit", 0)
        for page in pages
    ):
        warnings.append("PAGE_RECORD_COUNT_MISMATCH")

    return {
        "pages_examined": len(pages),
        "records_retrieved": actual_records,
        "expected_total": expected_total,
        "count_matches_expected": (
            actual_records == expected_total
            if expected_total is not None else None
        ),
        "api_totals_observed": sorted(
            value for value in totals if value is not None
        ),
        "api_update_dates_observed": sorted(
            value for value in update_dates if value is not None
        ),
        "warnings": warnings,
        "automatic_deletion_performed": False,
        "automatic_merging_performed": False
    }


def run_quality_audit(reports, pages, expected_total=None):
    """Run report-level and page-level quality checks."""

    report_audit = audit_reports(reports)

    page_audit = audit_page_metadata(
        pages,
        expected_total=expected_total
    )

    return {
        "report_quality": report_audit,
        "retrieval_quality": page_audit,
        "overall_review_required": (
            report_audit["human_review_required_count"] > 0
            or bool(page_audit["warnings"])
        ),
        "clinical_decision_made": False,
        "causality_confirmed": False
    }
