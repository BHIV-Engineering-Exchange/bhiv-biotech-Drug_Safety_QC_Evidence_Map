
import json

import pytest

import faers.pilot_2025.retrieval as retrieval


@pytest.fixture
def pilot_config():
    config = retrieval.load_config()

    config["retrieval"]["page_size"] = 2
    config["retrieval"]["maximum_skip"] = 25000
    config["retrieval"]["maximum_retries"] = 0

    return config


def make_page(skip, reports, total=4, updated="2026-10-28"):
    raw_text = json.dumps({"results": reports})

    return {
        "source": "FDA OpenFDA",
        "source_endpoint": "https://api.fda.gov/drug/event.json",
        "retrieval_timestamp": "2026-12-31T10:00:00+00:00",
        "request_url": f"https://api.fda.gov/drug/event.json?skip={skip}",
        "query_parameters": {"limit": 2, "skip": skip},
        "api_last_updated": updated,
        "total_matching_records": total,
        "records_retrieved": len(reports),
        "raw_response_text": raw_text,
        "reports": reports
    }


def test_multi_page_records_reach_quality_audit(
    pilot_config, tmp_path, monkeypatch
):
    pages = [
        make_page(0, [{"safetyreportid": "R001"}]),
        make_page(2, [{"safetyreportid": "R002"}])
    ]

    calls = {"count": 0}
    audited = {}

    def fake_fetch(**kwargs):
        result = pages[calls["count"]]
        calls["count"] += 1
        return result

    def fake_audit(reports, saved_pages, expected_total):
        audited["reports"] = reports
        audited["pages"] = saved_pages

        return {
            "overall_review_required": False,
            "report_quality": {
                "version_metadata": [],
                "records_examined": len(reports)
            },
            "retrieval_quality": {"warnings": []}
        }

    monkeypatch.setattr(retrieval, "fetch_with_retries", fake_fetch)
    monkeypatch.setattr(retrieval, "run_quality_audit", fake_audit)
    monkeypatch.setattr(retrieval.time, "sleep", lambda _: None)

    result = retrieval.retrieve_medicine(
        pilot_config,
        "TESTDRUG",
        output_directory=tmp_path / "raw"
    )

    assert calls["count"] == 2
    assert len(audited["reports"]) == 2
    assert [
        report["safetyreportid"]
        for report in audited["reports"]
    ] == ["R001", "R002"]

    assert len(audited["pages"]) == 2
    assert result["records_saved"] == 2
    assert result["reports_collected_for_audit"] == 2


def test_duplicate_report_ids_across_pages_are_preserved(
    pilot_config, tmp_path, monkeypatch
):
    pages = [
        make_page(0, [{"safetyreportid": "R001"}]),
        make_page(2, [{"safetyreportid": "R001"}])
    ]

    calls = {"count": 0}
    audited = {}

    def fake_fetch(**kwargs):
        result = pages[calls["count"]]
        calls["count"] += 1
        return result

    def fake_audit(reports, saved_pages, expected_total):
        audited["reports"] = reports

        return {
            "overall_review_required": True,
            "report_quality": {
                "version_metadata": [],
                "records_examined": len(reports)
            },
            "retrieval_quality": {"warnings": []}
        }

    monkeypatch.setattr(retrieval, "fetch_with_retries", fake_fetch)
    monkeypatch.setattr(retrieval, "run_quality_audit", fake_audit)
    monkeypatch.setattr(retrieval.time, "sleep", lambda _: None)

    result = retrieval.retrieve_medicine(
        pilot_config,
        "TESTDRUG",
        output_directory=tmp_path / "raw"
    )

    assert len(audited["reports"]) == 2
    assert result["records_saved"] == 2
    assert result["data_quality_review_required"] is True


def test_existing_output_prevents_api_request(
    pilot_config, tmp_path, monkeypatch
):
    raw_directory = tmp_path / "raw"
    raw_directory.mkdir()

    existing = raw_directory / "testdrug_page_0001.json"
    existing.write_text("original evidence", encoding="utf-8")

    calls = {"count": 0}

    def fake_fetch(**kwargs):
        calls["count"] += 1
        raise AssertionError("API must not be called")

    monkeypatch.setattr(retrieval, "fetch_with_retries", fake_fetch)

    with pytest.raises(FileExistsError):
        retrieval.retrieve_medicine(
            pilot_config,
            "TESTDRUG",
            output_directory=raw_directory
        )

    assert calls["count"] == 0
    assert existing.read_text(encoding="utf-8") == "original evidence"


def test_partial_multi_page_retrieval_is_incomplete(
    pilot_config, tmp_path, monkeypatch
):
    first_page = make_page(
        0,
        [{"safetyreportid": "R001"}, {"safetyreportid": "R002"}]
    )

    audited = {}

    def fake_fetch(**kwargs):
        return first_page

    def fake_audit(reports, saved_pages, expected_total):
        audited["count"] = len(reports)

        return {
            "overall_review_required": True,
            "report_quality": {
                "version_metadata": [],
                "records_examined": len(reports)
            },
            "retrieval_quality": {"warnings": []}
        }

    monkeypatch.setattr(retrieval, "fetch_with_retries", fake_fetch)
    monkeypatch.setattr(retrieval, "run_quality_audit", fake_audit)
    monkeypatch.setattr(retrieval.time, "sleep", lambda _: None)

    result = retrieval.retrieve_medicine(
        pilot_config,
        "TESTDRUG",
        output_directory=tmp_path / "raw",
        max_pages=1
    )

    assert audited["count"] == 2
    assert result["records_saved"] == 2
    assert result["retrieval_complete"] is False

def test_api_total_change_is_reported(
    pilot_config, tmp_path, monkeypatch
):
    pages = [
        make_page(0, [{"safetyreportid": "R001"}], total=4),
        make_page(2, [{"safetyreportid": "R002"}], total=5)
    ]

    calls = {"count": 0}

    def fake_fetch(**kwargs):
        result = pages[calls["count"]]
        calls["count"] += 1
        return result

    monkeypatch.setattr(retrieval, "fetch_with_retries", fake_fetch)
    monkeypatch.setattr(retrieval.time, "sleep", lambda _: None)

    result = retrieval.retrieve_medicine(
        pilot_config,
        "TESTDRUG",
        output_directory=tmp_path / "raw"
    )

    assert any("Total changed" in warning for warning in result["warnings"])
    assert result["retrieval_complete"] is False
    assert "INCONSISTENT_API_TOTALS" in (
        result["retrieval_quality_summary"]["warnings"]
    )


def test_api_update_date_change_is_reported(
    pilot_config, tmp_path, monkeypatch
):
    pages = [
        make_page(0, [{"safetyreportid": "R001"}]),
        make_page(
            2,
            [{"safetyreportid": "R002"}],
            updated="2026-11-01"
        )
    ]

    calls = {"count": 0}

    def fake_fetch(**kwargs):
        result = pages[calls["count"]]
        calls["count"] += 1
        return result

    monkeypatch.setattr(retrieval, "fetch_with_retries", fake_fetch)
    monkeypatch.setattr(retrieval.time, "sleep", lambda _: None)

    result = retrieval.retrieve_medicine(
        pilot_config,
        "TESTDRUG",
        output_directory=tmp_path / "raw"
    )

    assert any(
        "API last_updated changed" in warning
        for warning in result["warnings"]
    )
    assert result["retrieval_complete"] is False
    assert "INCONSISTENT_API_UPDATE_DATES" in (
        result["retrieval_quality_summary"]["warnings"]
    )


def test_later_page_failure_does_not_create_complete_summary(
    pilot_config, tmp_path, monkeypatch
):
    calls = {"count": 0}
    raw_directory = tmp_path / "raw"

    def fake_fetch(**kwargs):
        calls["count"] += 1

        if calls["count"] == 1:
            return make_page(
                0,
                [
                    {"safetyreportid": "R001"},
                    {"safetyreportid": "R002"}
                ]
            )

        raise RuntimeError("Simulated second-page failure")

    monkeypatch.setattr(retrieval, "fetch_with_retries", fake_fetch)
    monkeypatch.setattr(retrieval.time, "sleep", lambda _: None)

    with pytest.raises(RuntimeError, match="second-page failure"):
        retrieval.retrieve_medicine(
            pilot_config,
            "TESTDRUG",
            output_directory=raw_directory
        )

    assert calls["count"] == 2

    # First page remains preserved.
    assert (raw_directory / "testdrug_page_0001.json").exists()

    # No complete retrieval summary or quality audit is produced.
    assert not (raw_directory / "testdrug_retrieval_summary.json").exists()
    assert not (tmp_path / "reports" / "testdrug_quality_audit.json").exists()
