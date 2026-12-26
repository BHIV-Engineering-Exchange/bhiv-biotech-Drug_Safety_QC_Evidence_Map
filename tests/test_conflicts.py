from conflicts.detect_conflicts import detect_conflicts


def test_observation_conflict():
    records = [
        {
            "evidence_id": "EV-004",
            "source": "Source A",
            "drug_product": "Drug A",
            "observation": "Signal present"
        },
        {
            "evidence_id": "EV-017",
            "source": "Source B",
            "drug_product": "Drug A",
            "observation": "Signal not observed"
        }
    ]

    result = detect_conflicts(records)

    assert len(result) == 1

    conflict = result[0]

    assert conflict["conflict_type"] == "OBSERVATION_CONFLICT"
    assert conflict["evidence_ids"] == ["EV-004", "EV-017"]
    assert conflict["human_review_required"] is True
def test_different_drugs_are_not_flagged_as_conflicts():
    records = [
        {
            "evidence_id": "EV-201",
            "source": "Source A",
            "drug_product": "Drug A",
            "evidence_type": "LITERATURE",
            "observation": "Signal present"
        },
        {
            "evidence_id": "EV-202",
            "source": "Source B",
            "drug_product": "Drug B",
            "evidence_type": "LITERATURE",
            "observation": "Signal not observed"
        }
    ]

    result = detect_conflicts(records)

    assert result == []


def test_different_evidence_types_are_not_flagged_as_conflicts():
    records = [
        {
            "evidence_id": "EV-203",
            "source": "Source A",
            "drug_product": "Drug A",
            "evidence_type": "LITERATURE",
            "observation": "Signal present"
        },
        {
            "evidence_id": "EV-204",
            "source": "Source B",
            "drug_product": "Drug A",
            "evidence_type": "LABORATORY RESULT",
            "observation": "Signal not observed"
        }
    ]

    result = detect_conflicts(records)

    assert result == []
