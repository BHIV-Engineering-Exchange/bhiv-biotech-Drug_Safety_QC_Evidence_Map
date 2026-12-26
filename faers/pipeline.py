"""
FAERS Integrated Pipeline

Connects FDA OpenFDA ingestion, normalization, version handling,
descriptive analysis, and human-review flag generation.

No clinical or causality decisions are made.
"""

import json
import hashlib
from pathlib import Path

from faers.ingestion import fetch_faers_reports
from faers.normalization import normalize_faers_report
from faers.version_handling import inspect_report_versions
from faers.analysis import generate_descriptive_aggregates
from faers.review_flags import generate_review_flags


def run_faers_pipeline(
    limit=10,
    skip=0,
    search=None,
    output_path="faers/output/faers_analysis_output.json"
):
    """
    Run the complete FAERS ingestion-to-analysis workflow.
    """

    # 1. Retrieve reports from FDA OpenFDA.
    ingestion_result = fetch_faers_reports(
        limit=limit,
        skip=skip,
        search=search
    )

    raw_reports = ingestion_result["reports"]

    # 2. Normalize drug and reaction terms.
    normalized_reports = [
        normalize_faers_report(report)
        for report in raw_reports
    ]

    # 3. Inspect report versions and duplicate references.
    version_metadata = inspect_report_versions(raw_reports)
        # 3A. Combine normalization and version review status.
    if len(normalized_reports) != len(version_metadata):
        raise ValueError(
            "Normalized reports and version metadata counts do not match."
        )

    for normalized, version in zip(
        normalized_reports,
        version_metadata
    ):
        normalization_flags = normalized.get("review_flags", [])
        version_flags = version.get("review_flags", [])

        normalized["normalization_review_required"] = (
            normalized.get("review_required", False)
        )

        normalized["version_review_required"] = (
            version.get("review_required", False)
        )

        normalized["review_flags"] = list(dict.fromkeys(
            normalization_flags + version_flags
        ))

        normalized["review_required"] = (
            normalized["normalization_review_required"]
            or normalized["version_review_required"]
        )

    # 4. Generate descriptive reporting aggregates.
    analysis_result = generate_descriptive_aggregates(
        normalized_reports,
        version_metadata
    )

    # 5. Generate consolidated human-review flags.
    review_result = generate_review_flags(
        raw_reports,
        normalized_reports,
        version_metadata
    )

    # 6. Assemble the final output.
    output = {
        "pipeline_status": "COMPLETED",
        "source_metadata": {
            "source": ingestion_result["source"],
            "source_endpoint": ingestion_result["source_endpoint"],
            "retrieval_timestamp": ingestion_result["retrieval_timestamp"],
            "query_parameters": ingestion_result["query_parameters"],
            "api_last_updated": ingestion_result["api_last_updated"],
            "total_matching_records": ingestion_result[
                "total_matching_records"
            ],
            "records_retrieved": ingestion_result["records_retrieved"]
        },
        "normalized_reports": normalized_reports,
        "version_metadata": version_metadata,
        "descriptive_analysis": analysis_result,
        "human_review": review_result,
        "limitations": ingestion_result["limitations"]
    }

    # 7. Save the output JSON.
    destination = Path(output_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    with destination.open("w", encoding="utf-8") as file:
        json.dump(output, file, indent=4, ensure_ascii=False)

    # 8. Save final verification from the same pipeline execution.
    verification_path = destination.parent / "final_verification.json"

    with verification_path.open("w", encoding="utf-8") as file:
        json.dump(output, file, indent=4, ensure_ascii=False)

    # 9. Preserve the original OpenFDA response and retrieval metadata.
    raw_response_text = ingestion_result.get("raw_response_text", "")

    try:
        raw_response = json.loads(raw_response_text) if raw_response_text else {}
    except json.JSONDecodeError:
        raw_response = {}

    raw_evidence = {
        "evidence_type": "RAW_OPENFDA_API_RESPONSE",
        "source": ingestion_result["source"],
        "source_endpoint": ingestion_result["source_endpoint"],
        "request_url": ingestion_result.get("request_url"),
        "query_parameters": ingestion_result["query_parameters"],
        "retrieval_timestamp": ingestion_result["retrieval_timestamp"],
        "api_last_updated": ingestion_result["api_last_updated"],
        "total_matching_records": ingestion_result["total_matching_records"],
        "records_retrieved": ingestion_result["records_retrieved"],
        "raw_response_sha256": hashlib.sha256(
            raw_response_text.encode("utf-8")
        ).hexdigest(),
        "raw_response_text": raw_response_text,
        "raw_response": raw_response,
        "limitations": ingestion_result["limitations"]
    }

    raw_evidence_path = destination.parent / "raw_openfda_evidence.json"

    with raw_evidence_path.open("w", encoding="utf-8") as file:
        json.dump(raw_evidence, file, indent=4, ensure_ascii=False)

    return {
        "pipeline_status": output["pipeline_status"],
        "records_retrieved": len(raw_reports),
        "reports_requiring_review": review_result[
            "reports_requiring_review"
        ],
        "output_file": str(destination)
    }


if __name__ == "__main__":
    result = run_faers_pipeline(limit=10)
    print(json.dumps(result, indent=4))
