import pytest

from faers.version_handling import extract_report_metadata


def test_openfda_duplicate_reference_list_is_accepted():
    report = {
        "safetyreportid": "10144708",
        "safetyreportversion": "3",
        "duplicate": "1",
        "reportduplicate": [
            {
                "duplicatesource": "VALIDUS PHARMACEUTICALS LLC",
                "duplicatenumb": "US-VALIDUS-PHARMACEUTICALS-2015"
            },
            {
                "duplicatesource": "SANOFI",
                "duplicatenumb": "US-SANOFI-2013"
            }
        ]
    }

    result = extract_report_metadata(report)

    assert isinstance(result["duplicate_reference"], list)
    assert len(result["duplicate_reference"]) == 2
    assert result["duplicate_sources"] == [
        "VALIDUS PHARMACEUTICALS LLC",
        "SANOFI"
    ]
    assert result["duplicate_numbers"] == [
        "US-VALIDUS-PHARMACEUTICALS-2015",
        "US-SANOFI-2013"
    ]
    assert "INVALID_DUPLICATE_REFERENCE" not in result["review_flags"]
    assert "POTENTIAL_DUPLICATE_CASE_REFERENCE" in result["review_flags"]
    assert result["review_required"] is True


def test_malformed_entry_in_duplicate_reference_list_is_flagged():
    report = {
        "safetyreportid": "TEST_LIST_INVALID",
        "safetyreportversion": "1",
        "reportduplicate": [
            {
                "duplicatesource": "FDA",
                "duplicatenumb": "REF123"
            },
            "invalid entry"
        ]
    }

    result = extract_report_metadata(report)

    assert "INVALID_DUPLICATE_REFERENCE" in result["review_flags"]
    assert "POTENTIAL_DUPLICATE_CASE_REFERENCE" in result["review_flags"]
    assert result["duplicate_numbers"] == ["REF123"]
    assert result["review_required"] is True


def test_empty_duplicate_reference_list_does_not_create_duplicate_flag():
    report = {
        "safetyreportid": "TEST_EMPTY_LIST",
        "safetyreportversion": "1",
        "reportduplicate": []
    }

    result = extract_report_metadata(report)

    assert result["duplicate_reference"] == []
    assert "POTENTIAL_DUPLICATE_CASE_REFERENCE" not in result["review_flags"]
    assert result["review_required"] is False
