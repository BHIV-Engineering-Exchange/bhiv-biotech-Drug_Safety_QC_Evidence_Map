import hashlib
import json

import pytest

from faers.pilot_2025.retrieval import (
    build_page_plan,
    build_search_query,
    calculate_sha256,
    fetch_with_retries,
    load_config,
    save_raw_page
)


@pytest.fixture
def config():
    return load_config()


def test_configuration_has_three_approved_medicines(config):
    names = [m["name"] for m in config["medicines"]]

    assert names == [
        "ATORVASTATIN",
        "METFORMIN",
        "IBUPROFEN"
    ]


def test_date_filtered_query(config):
    query = build_search_query(config, "ATORVASTATIN")

    assert query == (
        "receivedate:[20250101 TO 20251231] AND "
        "patient.drug.openfda.generic_name:ATORVASTATIN"
    )


@pytest.mark.parametrize(
    "total, expected_pages, expected_last",
    [
        (11028, 23, {"skip": 11000, "limit": 28}),
        (25635, 51, {"skip": 25000, "limit": 635}),
        (15798, 32, {"skip": 15500, "limit": 298})
    ]
)
def test_page_plan(total, expected_pages, expected_last):
    pages = build_page_plan(total, 500, 25000)

    assert len(pages) == expected_pages
    assert pages[-1] == expected_last
    assert sum(page["limit"] for page in pages) == total
    assert all(page["skip"] <= 25000 for page in pages)


def test_empty_page_plan():
    assert build_page_plan(0, 500, 25000) == []
def test_maximum_skip_boundary():
    pages = build_page_plan(26000, 500, 25000)

    assert pages[-1] == {"skip": 25000, "limit": 1000}
    assert sum(page["limit"] for page in pages) == 26000


def test_records_beyond_maximum_skip_limit_raise_error():
    with pytest.raises(ValueError, match="separately validated pagination strategy"):
        build_page_plan(26001, 500, 25000)


def test_invalid_page_total():
    with pytest.raises(ValueError):
        build_page_plan(-1, 500, 25000)


def test_sha256():
    expected = hashlib.sha256(b"test").hexdigest()

    assert calculate_sha256("test") == expected


def test_raw_page_preservation(tmp_path):
    raw_text = '{"results":[{"safetyreportid":"TEST001"}]}'

    sample = {
        "source": "FDA OpenFDA",
        "source_endpoint": "https://api.fda.gov/drug/event.json",
        "retrieval_timestamp": "2026-12-31T10:00:00+00:00",
        "request_url": "https://api.fda.gov/drug/event.json?limit=1",
        "query_parameters": {"limit": 1, "skip": 0},
        "api_last_updated": "2026-10-28",
        "total_matching_records": 1,
        "records_retrieved": 1,
        "raw_response_text": raw_text
    }

    result = save_raw_page(
        "TESTDRUG",
        1,
        sample,
        tmp_path
    )

    saved_file = tmp_path / "testdrug_page_0001.json"

    assert saved_file.exists()
    assert result["records_retrieved"] == 1
    assert result["sha256"] == hashlib.sha256(
        raw_text.encode("utf-8")
    ).hexdigest()

    saved_data = json.loads(saved_file.read_text(encoding="utf-8"))

    assert saved_data["raw_response_text"] == raw_text
    assert saved_data["raw_response_sha256"] == result["sha256"]


def test_retry_succeeds_after_temporary_failures(monkeypatch):
    import faers.pilot_2025.retrieval as retrieval

    attempts = {"count": 0}

    def fake_fetch(**kwargs):
        attempts["count"] += 1

        if attempts["count"] < 3:
            raise RuntimeError("Temporary network failure")

        return {"source": "FDA OpenFDA"}

    monkeypatch.setattr(
        retrieval,
        "fetch_faers_reports",
        fake_fetch
    )

    monkeypatch.setattr(
        retrieval.time,
        "sleep",
        lambda seconds: None
    )

    result = fetch_with_retries(
        1, 0, "TEST_QUERY", 10, 3, 0
    )

    assert result["source"] == "FDA OpenFDA"
    assert attempts["count"] == 3


def test_retry_stops_after_maximum_attempts(monkeypatch):
    import faers.pilot_2025.retrieval as retrieval

    attempts = {"count": 0}

    def fake_fetch(**kwargs):
        attempts["count"] += 1
        raise RuntimeError("Temporary network failure")

    monkeypatch.setattr(
        retrieval,
        "fetch_faers_reports",
        fake_fetch
    )

    monkeypatch.setattr(
        retrieval.time,
        "sleep",
        lambda seconds: None
    )

    with pytest.raises(RuntimeError):
        fetch_with_retries(
            1, 0, "TEST_QUERY", 10, 2, 0
        )

    assert attempts["count"] == 3


def test_permanent_http_error_is_not_retried(monkeypatch):
    import faers.pilot_2025.retrieval as retrieval

    attempts = {"count": 0}

    def fake_fetch(**kwargs):
        attempts["count"] += 1
        raise RuntimeError("OpenFDA returned HTTP error 403: Forbidden")

    monkeypatch.setattr(
        retrieval,
        "fetch_faers_reports",
        fake_fetch
    )

    with pytest.raises(RuntimeError):
        fetch_with_retries(
            1, 0, "TEST_QUERY", 10, 3, 0
        )

    assert attempts["count"] == 1
