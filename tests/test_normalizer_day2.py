import hashlib

import pytest

from normalization.normalize_evidence import (
    REQUIRED_CSV_COLUMNS,
    calculate_file_sha256,
    load_csv,
    normalize_date,
    parse_human_review_flag,
)


def test_valid_csv_headers(tmp_path):
    csv_file = tmp_path / "valid.csv"
    headers = ",".join(sorted(REQUIRED_CSV_COLUMNS))
    csv_file.write_text(headers + "\n", encoding="utf-8")

    records = load_csv(csv_file)

    assert records == []


def test_missing_csv_headers_raise_error(tmp_path):
    csv_file = tmp_path / "invalid.csv"
    csv_file.write_text(
        "Evidence_ID,Source\n",
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="missing required columns"):
        load_csv(csv_file)


def test_human_review_yes():
    assert parse_human_review_flag("Yes") is True


def test_human_review_no():
    assert parse_human_review_flag("No") is False


def test_invalid_human_review_flag():
    with pytest.raises(ValueError, match="Expected Yes or No"):
        parse_human_review_flag("Maybe")


def test_valid_date():
    assert normalize_date("2026-08-01") == "2026-08-01"


def test_invalid_date():
    with pytest.raises(ValueError, match="Expected YYYY-MM-DD"):
        normalize_date("2026-15-45")


def test_missing_date():
    assert normalize_date("") == ""


def test_sha256_file_fingerprint(tmp_path):
    test_file = tmp_path / "sample.txt"
    test_file.write_text("BHIV Drug Safety", encoding="utf-8")

    expected_hash = hashlib.sha256(
        b"BHIV Drug Safety"
    ).hexdigest()

    assert calculate_file_sha256(test_file) == expected_hash
