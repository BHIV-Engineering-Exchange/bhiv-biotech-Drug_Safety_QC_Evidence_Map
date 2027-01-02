"""
FAERS Human Review Flags Module

Purpose:
Consolidate validation, normalization, and version-related
review flags for FAERS reports.

This module identifies records requiring human attention.
It does not make clinical or causality decisions.
"""


def generate_review_flags(
    raw_reports,
    normalized_reports,
    version_metadata
):
    """
    Generate a consolidated human-review queue.

    Each report retains its original report ID and all
    applicable review flags.

    No records are deleted or automatically merged.
    """

    if not isinstance(raw_reports, list):
        raise ValueError("raw_reports must be a list.")

    if not isinstance(normalized_reports, list):
        raise ValueError("normalized_reports must be a list.")

    if not isinstance(version_metadata, list):
        raise ValueError("version_metadata must be a list.")

    if not (
        len(raw_reports)
        == len(normalized_reports)
        == len(version_metadata)
    ):
        raise ValueError(
            "All three inputs must contain the same number of reports."
        )

    review_queue = []

    for raw, normalized, version in zip(
        raw_reports,
        normalized_reports,
        version_metadata
    ):

        if not isinstance(raw, dict):
            raise ValueError("Each raw report must be a dictionary.")

        if not isinstance(normalized, dict):
            raise ValueError(
                "Each normalized report must be a dictionary."
            )

        if not isinstance(version, dict):
            raise ValueError(
                "Each version metadata record must be a dictionary."
            )

        report_id = (
            normalized.get("report_id")
            or raw.get("safetyreportid")
        )

        flags = []

        flags.extend(normalized.get("review_flags", []))
        flags.extend(version.get("review_flags", []))

        # Remove repeated flags while preserving their order.
        flags = list(dict.fromkeys(flags))

        if normalized.get("review_required") or version.get(
            "review_required"
        ):
            if not flags:
                flags.append("REVIEW_REQUIRED")

        if flags:
            review_queue.append({
                "report_id": report_id,
                "review_required": True,
                "review_flags": flags,
                "clinical_decision": False,
                "causality_confirmed": False
            })

    return {
        "total_reports_checked": len(raw_reports),
        "reports_requiring_review": len(review_queue),
        "review_queue": review_queue,
        "limitations": [
            "Review flags identify records requiring human attention.",
            "Flags do not establish an adverse drug reaction.",
            "Flags do not establish drug-event causality.",
            "No clinical decisions are made automatically.",
            "No reports are automatically deleted or merged."
        ]
    }