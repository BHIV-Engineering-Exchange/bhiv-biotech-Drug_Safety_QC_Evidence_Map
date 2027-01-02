"""
FAERS Descriptive Analysis Module

Purpose:
Generate descriptive reporting aggregates from normalized
FAERS reports.

This module does not calculate incidence, risk, or causality.
"""

from collections import Counter


def generate_descriptive_aggregates(
    normalized_reports,
    version_metadata=None
):
    """
    Generate descriptive counts for normalized FAERS reports.

    Drug and reaction frequencies are counted separately.
    No drug-reaction association is inferred.
    """

    if not isinstance(normalized_reports, list):
        raise ValueError("normalized_reports must be a list.")

    if version_metadata is None:
        version_metadata = []

    if not isinstance(version_metadata, list):
        raise ValueError("version_metadata must be a list.")

    if version_metadata and len(version_metadata) != len(normalized_reports):
        raise ValueError(
            "version_metadata and normalized_reports must have equal lengths."
        )

    drug_counts = Counter()
    reaction_counts = Counter()

    reports_requiring_review = 0
    report_ids = []

    for index, report in enumerate(normalized_reports):

        if not isinstance(report, dict):
            raise ValueError("Each normalized report must be a dictionary.")

        report_ids.append(report.get("report_id"))

        for drug in report.get("drugs", []):
            term = drug.get("normalized_term")

            if term:
                drug_counts[term] += 1

        for reaction in report.get("reactions", []):
            term = reaction.get("normalized_term")

            if term:
                reaction_counts[term] += 1

        review_required = bool(report.get("review_required"))

        if version_metadata:
            version_record = version_metadata[index]

            if not isinstance(version_record, dict):
                raise ValueError("Each version metadata record must be a dictionary.")

            review_required = (
                review_required
                or bool(version_record.get("review_required"))
            )

        if review_required:
            reports_requiring_review += 1

    return {
        "analysis_type": "Descriptive FAERS reporting aggregates",
        "reports_processed": len(normalized_reports),
        "reports_requiring_human_review": reports_requiring_review,
        "unique_report_ids": len(set(
            report_id for report_id in report_ids if report_id
        )),
        "drug_term_frequency": dict(drug_counts.most_common()),
        "reaction_term_frequency": dict(reaction_counts.most_common()),
        "interpretation_limitations": [
            "Counts represent submitted reports, not incidence.",
            "Reporting frequency does not establish risk.",
            "Reported events do not establish causality.",
            "Drug and reaction frequencies are calculated separately.",
            "No drug-reaction association is inferred.",
            "Human review is required for interpretation."
        ]
    }