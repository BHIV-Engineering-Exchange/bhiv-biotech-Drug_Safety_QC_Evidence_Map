"""
FAERS 2025 Pilot Retrieval Module

Retrieves date-filtered FAERS reports for approved medicines.
Preserves each original API response and its retrieval metadata.

No clinical or causality decisions are made.
"""

import hashlib
import json
import time

from pathlib import Path

from faers.ingestion import fetch_faers_reports
from faers.pilot_2025.quality_checks import run_quality_audit


CONFIG_PATH = Path(__file__).with_name("config.json")
OUTPUT_RAW = Path(__file__).parent / "output" / "raw"


def load_config(config_path=CONFIG_PATH):
    """Load and validate pilot configuration."""

    with open(config_path, "r", encoding="utf-8-sig") as file:
        config = json.load(file)

    required = [
        "source_endpoint",
        "date_range",
        "search_field",
        "medicines",
        "retrieval"
    ]

    for field in required:
        if field not in config:
            raise ValueError(f"Missing configuration field: {field}")

    return config


def build_search_query(config, medicine):
    """Build the approved date-filtered OpenFDA search expression."""

    start = config["date_range"]["start"]
    end = config["date_range"]["end"]
    field = config["search_field"]

    if not start.isdigit() or not end.isdigit():
        raise ValueError("Date values must use YYYYMMDD format.")

    if start > end:
        raise ValueError("Start date cannot be after end date.")

    name = medicine.strip().upper()

    if not name:
        raise ValueError("Medicine name cannot be empty.")

    return (
        f'{config["date_field"]}:[{start} TO {end}] AND '
        f'{field}:{name}'
    )


def calculate_sha256(raw_text):
    """Calculate SHA-256 of the exact original response text."""

    return hashlib.sha256(
        raw_text.encode("utf-8")
    ).hexdigest()


def fetch_with_retries(
    limit,
    skip,
    search,
    timeout,
    maximum_retries,
    backoff_seconds
):
    """Fetch one page with bounded retries for temporary failures."""

    for attempt in range(maximum_retries + 1):
        try:
            return fetch_faers_reports(
                limit=limit,
                skip=skip,
                search=search,
                timeout=timeout
            )

        except RuntimeError as error:
            message = str(error)

            # Do not retry permanent client-side HTTP errors.
            if "HTTP error" in message:
                if any(
                    f"HTTP error {code}" in message
                    for code in (400, 401, 403, 404)
                ):
                    raise

            if attempt >= maximum_retries:
                raise

            delay = backoff_seconds * (2 ** attempt)
            print(
                f"Request failed. Retry {attempt + 1}/"
                f"{maximum_retries} after {delay} seconds."
            )
            time.sleep(delay)

    raise RuntimeError("Request failed after all retry attempts.")


def build_page_plan(total_records, page_size, maximum_skip):
    """Create valid pages, including a final page at the maximum skip."""

    if not isinstance(total_records, int) or total_records < 0:
        raise ValueError("Invalid total record count.")

    if page_size < 1:
        raise ValueError("Page size must be positive.")

    if total_records == 0:
        return []

    if total_records <= maximum_skip:
        offsets = list(range(0, total_records, page_size))
    else:
        offsets = list(range(0, maximum_skip, page_size))
        offsets.append(maximum_skip)

    pages = []

    for offset in offsets:
        remaining = total_records - offset

        if offset == maximum_skip and total_records > maximum_skip:
            limit = min(1000, remaining)
        else:
            limit = min(page_size, remaining)

        if limit <= 0:
            continue

        if remaining > 1000 and offset == maximum_skip:
            raise ValueError(
                "Remaining records exceed the API limit at maximum skip. "
                "A separately validated pagination strategy is required."
            )

        pages.append({
            "skip": offset,
            "limit": limit
        })

    return pages


def save_raw_page(
    medicine,
    page_number,
    ingestion_result,
    output_directory=OUTPUT_RAW
):
    """Save one raw API page and its provenance metadata."""

    output_directory = Path(output_directory)
    output_directory.mkdir(parents=True, exist_ok=True)

    raw_text = ingestion_result["raw_response_text"]
    digest = calculate_sha256(raw_text)

    filename = (
        f"{medicine.lower()}_page_{page_number:04d}.json"
    )

    destination = output_directory / filename
    if destination.exists():
        raise FileExistsError(
            f"Refusing to overwrite existing raw page: {destination}"
        )

    evidence = {
        "medicine": medicine,
        "page_number": page_number,
        "source": ingestion_result["source"],
        "source_endpoint": ingestion_result["source_endpoint"],
        "retrieval_timestamp": ingestion_result["retrieval_timestamp"],
        "request_url": ingestion_result["request_url"],
        "query_parameters": ingestion_result["query_parameters"],
        "api_last_updated": ingestion_result["api_last_updated"],
        "total_matching_records": ingestion_result[
            "total_matching_records"
        ],
        "records_retrieved": ingestion_result["records_retrieved"],
        "raw_response_sha256": digest,
        "raw_response_text": raw_text
    }

    with open(destination, "w", encoding="utf-8") as file:
        json.dump(evidence, file, indent=2, ensure_ascii=False)

    return {
        "file": str(destination),
        "sha256": digest,
        "records_retrieved": ingestion_result["records_retrieved"],
        "total_matching_records": ingestion_result["total_matching_records"],
        "api_last_updated": ingestion_result["api_last_updated"]
    }


def retrieve_medicine(
    config,
    medicine,
    output_directory=OUTPUT_RAW,
    max_pages=None
):
    """
    Retrieve all pages for one medicine.

    max_pages is intended for small controlled tests.
    Leave it as None for a complete retrieval.
    """

    retrieval = config["retrieval"]

    page_size = retrieval["page_size"]
    maximum_skip = retrieval["maximum_skip"]
    timeout = retrieval["timeout_seconds"]
    maximum_retries = retrieval["maximum_retries"]
    backoff = retrieval["retry_backoff_seconds"]

    if not 1 <= page_size <= retrieval["maximum_limit"]:
        raise ValueError("Invalid configured page size.")

    if max_pages is not None and max_pages < 1:
        raise ValueError("max_pages must be positive.")

    query = build_search_query(config, medicine)

    output_directory = Path(output_directory)
    reports_directory = output_directory.parent / "reports"

    prefix = f"{medicine.lower()}_"
    existing_pages = list(
        output_directory.glob(f"{prefix}page_*.json")
    )
    summary_path = (
        output_directory
        / f"{medicine.lower()}_retrieval_summary.json"
    )
    audit_path = (
        reports_directory
        / f"{medicine.lower()}_quality_audit.json"
    )

    if existing_pages or summary_path.exists() or audit_path.exists():
        raise FileExistsError(
            f"Existing pilot evidence found for {medicine}. "
            "Use a new output location or review existing evidence first."
        )

    print(f"\nStarting retrieval: {medicine}")
    print(f"Query: {query}")

    # First request establishes the current total and API update date.
    first_page = fetch_with_retries(
        limit=page_size,
        skip=0,
        search=query,
        timeout=timeout,
        maximum_retries=maximum_retries,
        backoff_seconds=backoff
    )

    total = first_page["total_matching_records"]
    api_updated = first_page["api_last_updated"]

    if not isinstance(total, int) or total < 0:
        raise ValueError("OpenFDA returned an invalid total count.")

    page_plan = build_page_plan(
        total,
        page_size,
        maximum_skip
    )

    if max_pages is not None:
        page_plan = page_plan[:max_pages]

    saved_pages = []
    all_reports = []
    warnings = []

    for index, page in enumerate(page_plan):

        if index == 0:
            result = first_page
        else:
            result = fetch_with_retries(
                limit=page["limit"],
                skip=page["skip"],
                search=query,
                timeout=timeout,
                maximum_retries=maximum_retries,
                backoff_seconds=backoff
            )

        page_reports = result["reports"]
        if not isinstance(page_reports, list):
            raise ValueError("API page reports must be a list.")

        if len(page_reports) != result["records_retrieved"]:
            raise ValueError(
                "Report list length does not match records_retrieved."
            )

        all_reports.extend(page_reports)

        if result["total_matching_records"] != total:
            warnings.append(
                f"Total changed at offset {page['skip']}."
            )

        if result["api_last_updated"] != api_updated:
            warnings.append(
                f"API last_updated changed at offset {page['skip']}."
            )

        if result["records_retrieved"] != page["limit"]:
            warnings.append(
                f"Page count mismatch at offset {page['skip']}: "
                f"requested {page['limit']}, "
                f"received {result['records_retrieved']}."
            )

        saved = save_raw_page(
            medicine,
            index + 1,
            result,
            output_directory
        )

        saved_pages.append({
            "page_number": index + 1,
            "skip": page["skip"],
            "requested_limit": page["limit"],
            **saved
        })

        print(
            f"Saved page {index + 1}/{len(page_plan)}: "
            f"{saved['records_retrieved']} records"
        )

        # Small pause between requests.
        if index < len(page_plan) - 1:
            time.sleep(0.5)

    records_saved = sum(
        page["records_retrieved"]
        for page in saved_pages
    )

    complete = (
        len(saved_pages) == len(build_page_plan(
            total,
            page_size,
            maximum_skip
        ))
        and records_saved == total
        and not warnings
    )

    quality_audit = run_quality_audit(
        all_reports,
        saved_pages,
        expected_total=total
    )

    reports_directory.mkdir(parents=True, exist_ok=True)

    with open(audit_path, "x", encoding="utf-8") as file:
        json.dump(
            quality_audit,
            file,
            indent=2,
            ensure_ascii=False
        )

    # Keep the detailed per-report metadata in the separate audit file.
    compact_report_quality = {
        key: value
        for key, value in quality_audit["report_quality"].items()
        if key != "version_metadata"
    }

    summary = {
        "medicine": medicine,
        "search_query": query,
        "initial_total_matching_records": total,
        "initial_api_last_updated": api_updated,
        "pages_saved": len(saved_pages),
        "records_saved": records_saved,
        "reports_collected_for_audit": len(all_reports),
        "retrieval_complete": complete,
        "data_quality_review_required": (
            quality_audit["overall_review_required"]
        ),
        "quality_audit_file": str(audit_path),
        "report_quality_summary": compact_report_quality,
        "retrieval_quality_summary": (
            quality_audit["retrieval_quality"]
        ),
        "warnings": warnings,
        "pages": saved_pages
    }

    with open(summary_path, "x", encoding="utf-8") as file:
        json.dump(summary, file, indent=2, ensure_ascii=False)

    print(f"Retrieval summary: {summary_path}")
    print(f"Records saved: {records_saved}/{total}")
    print(f"Complete: {complete}")

    return summary


if __name__ == "__main__":
    print(
        "FAERS pilot retrieval module loaded. "
        "Use retrieve_medicine() after running the tests."
    )
