from duplicates.detect_duplicates import detect_duplicates


def test_duplicate_source_identifier():
    records = [
        {
            "evidence_id": "EV-001",
            "source": "FAERS",
            "source_identifier": "FAERS-1001",
            "drug_product": "Drug A",
            "observation": "Adverse event reported"
        },
        {
            "evidence_id": "EV-002",
            "source": "FAERS",
            "source_identifier": "FAERS-1001",
            "drug_product": "Drug A",
            "observation": "Adverse event reported"
        }
    ]

    result = detect_duplicates(records)

    assert len(result) >= 1
    assert result[0]["record_id"] == "EV-002"
    assert result[0]["duplicate_of"] == "EV-001"
    assert result[0]["human_review_required"] is True
def test_duplicate_evidence_id_is_flagged():
    records = [
        {
            "evidence_id": "EV-100",
            "source": "Source A",
            "drug_product": "Drug A",
            "observation": "Observation one"
        },
        {
            "evidence_id": "EV-100",
            "source": "Source B",
            "drug_product": "Drug B",
            "observation": "Observation two"
        }
    ]

    result = detect_duplicates(records)

    assert any(
        item["duplicate_type"] == "DUPLICATE_EVIDENCE_ID"
        for item in result
    )


def test_identical_content_is_flagged_without_merging():
    records = [
        {
            "evidence_id": "EV-101",
            "source": "Source A",
            "drug_product": "Drug A",
            "observation": "Headache reported"
        },
        {
            "evidence_id": "EV-102",
            "source": "Source B",
            "drug_product": "Drug A",
            "observation": "Headache reported"
        }
    ]

    original_count = len(records)

    result = detect_duplicates(records)

    assert any(
        item["duplicate_type"] == "CONTENT_DUPLICATE"
        for item in result
    )

    assert len(records) == original_count
    assert len({record["evidence_id"] for record in records}) == 2
