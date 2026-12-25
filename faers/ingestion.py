"""
FAERS Data Ingestion Module

Purpose:
Retrieve a bounded number of adverse event reports
from the official FDA OpenFDA API.

This module preserves original API records and retrieval
metadata. It does not make clinical or causality decisions.
"""

import json
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


API_URL = "https://api.fda.gov/drug/event.json"

MAX_LIMIT = 1000
MAX_SKIP = 25000
DEFAULT_TIMEOUT = 30


def fetch_faers_reports(limit=10, skip=0, search=None, timeout=DEFAULT_TIMEOUT):
    """
    Retrieve a bounded set of FAERS reports from OpenFDA.

    Parameters:
        limit (int): Number of reports to retrieve (1-1000).
        skip (int): Number of matching reports to skip (0-25000).
        search (str, optional): OpenFDA search expression.
        timeout (int): Request timeout in seconds.

    Returns:
        dict: Original reports with retrieval metadata.

    Raises:
        ValueError: If parameters or API response are invalid.
        RuntimeError: If the API request fails.
    """

    if not isinstance(limit, int) or isinstance(limit, bool):
        raise ValueError("limit must be an integer.")

    if not 1 <= limit <= MAX_LIMIT:
        raise ValueError("limit must be between 1 and 1000.")

    if not isinstance(skip, int) or isinstance(skip, bool):
        raise ValueError("skip must be an integer.")

    if not 0 <= skip <= MAX_SKIP:
        raise ValueError("skip must be between 0 and 25000.")

    if not isinstance(timeout, (int, float)) or timeout <= 0:
        raise ValueError("timeout must be a positive number.")

    if search is not None and (
        not isinstance(search, str) or not search.strip()
    ):
        raise ValueError("search must be a non-empty string.")

    parameters = {
        "limit": limit,
        "skip": skip,
    }

    if search is not None:
        parameters["search"] = search

    request_url = f"{API_URL}?{urlencode(parameters)}"

    request = Request(
        request_url,
        headers={"User-Agent": "DrugSafetyQCEvidenceMap/1.0"}
    )



    try:
        with urlopen(request, timeout=timeout) as response:
            raw_response = response.read().decode("utf-8")

        retrieval_timestamp = datetime.now(timezone.utc).isoformat()

        payload = json.loads(raw_response)

    except HTTPError as error:
        raise RuntimeError(
            f"OpenFDA returned HTTP error {error.code}: {error.reason}"
        ) from error

    except URLError as error:
        raise RuntimeError(
            f"Could not connect to OpenFDA: {error.reason}"
        ) from error

    except (TimeoutError, OSError) as error:
        raise RuntimeError(
            f"OpenFDA request failed: {error}"
        ) from error

    except json.JSONDecodeError as error:
        raise ValueError(
            "OpenFDA returned an invalid JSON response."
        ) from error

    if not isinstance(payload, dict):
        raise ValueError("Unexpected OpenFDA response structure.")

    metadata = payload.get("meta")
    reports = payload.get("results")

    if not isinstance(metadata, dict):
        raise ValueError("OpenFDA response is missing valid metadata.")

    if not isinstance(reports, list):
        raise ValueError("OpenFDA response is missing a valid results list.")

    metadata_results = metadata.get("results")
    if not isinstance(metadata_results, dict):
        raise ValueError("OpenFDA response contains invalid result metadata.")

    return {
        "source": "FDA OpenFDA",
        "source_endpoint": API_URL,
        "retrieval_timestamp": retrieval_timestamp,
        "request_url": request_url,
        "raw_response_text": raw_response,
        "query_parameters": parameters,
        "api_last_updated": metadata.get("last_updated"),
        "total_matching_records": metadata_results.get("total"),
        "records_retrieved": len(reports),
        "reports": reports,
        "limitations": [
            "FAERS reports are unvalidated.",
            "Reports do not establish causality.",
            "Report counts do not represent incidence.",
            "Human review is required."
        ]
    }


