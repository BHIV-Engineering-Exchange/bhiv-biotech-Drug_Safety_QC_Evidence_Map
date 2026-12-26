"""
FAERS Report Version and Duplicate Handling

Purpose:
Extract report identifiers, version information,
and duplicate-related metadata.

No reports are automatically deleted or merged.
"""

def extract_report_metadata(report):
    """
    Extract version and duplicate metadata from one FAERS report.

    Missing values are preserved as None.
    Original duplicate indicators are retained.
    """

    if not isinstance(report, dict):
        raise ValueError("Report must be a dictionary.")

    report_id = report.get("safetyreportid")
    report_version = report.get("safetyreportversion")

    duplicate_indicator = report.get("duplicate")
    duplicate_reference = report.get("reportduplicate")

    review_flags = []

    if not report_id:
        review_flags.append("MISSING_REPORT_ID")

    if report_version is None:
        review_flags.append("MISSING_REPORT_VERSION")

    if duplicate_indicator is not None and duplicate_indicator not in ("0", "1", 0, 1):
        review_flags.append("UNEXPECTED_DUPLICATE_INDICATOR")

    if duplicate_reference is not None and not isinstance(
        duplicate_reference, dict
    ):
        review_flags.append("INVALID_DUPLICATE_REFERENCE")

    duplicate_reference = (
        duplicate_reference
        if isinstance(duplicate_reference, dict)
        else None
    )
    if duplicate_reference is not None:
        review_flags.append("POTENTIAL_DUPLICATE_CASE_REFERENCE")

    return {
        "report_id": report_id,
        "report_version": report_version,
        "duplicate_indicator": duplicate_indicator,
        "duplicate_reference": duplicate_reference,
        "duplicate_source": (
            duplicate_reference.get("duplicatesource")
            if duplicate_reference else None
        ),
        "duplicate_number": (
            duplicate_reference.get("duplicatenumb")
            if duplicate_reference else None
        ),
        "review_required": bool(review_flags),
        "review_flags": review_flags
    }


def inspect_report_versions(reports):
    """
    Extract metadata for multiple reports.

    Repeated report IDs are flagged for review.
    No records are removed or merged.
    """

    if not isinstance(reports, list):
        raise ValueError("Reports must be provided as a list.")

    results = []
    report_id_counts = {}

    for report in reports:
        metadata = extract_report_metadata(report)
        results.append(metadata)

        report_id = metadata["report_id"]

        if report_id:
            report_id_counts[report_id] = (
                report_id_counts.get(report_id, 0) + 1
            )

    for metadata in results:
        report_id = metadata["report_id"]

        if report_id and report_id_counts[report_id] > 1:
            metadata["review_flags"].append(
                "REPEATED_REPORT_ID_IN_RETRIEVED_BATCH"
            )
            metadata["review_required"] = True

    return results
