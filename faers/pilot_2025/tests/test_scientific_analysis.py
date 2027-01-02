import pytest

from faers.pilot_2025.scientific_analysis import (
    normalize_term,
    identify_target_drugs,
    classify_drug_role,
    extract_report_drug_matches,
    extract_reactions,
    extract_seriousness,
    extract_demographics,
    analyse_reports,
)


def make_report():
    """Create a small synthetic FAERS-style report for testing."""
    return {
        "safetyreportid": "TEST001",
        "serious": "1",
        "seriousnesshospitalization": "1",
        "seriousnessdeath": "0",
        "patient": {
            "patientonsetage": "48",
            "patientonsetageunit": "801",
            "patientsex": "1",
            "drug": [
                {
                    "drugcharacterization": "2",
                    "medicinalproduct": "ATORVASTATIN CALCIUM",
                    "openfda": {
                        "generic_name": ["atorvastatin"]
                    },
                },
                {
                    "drugcharacterization": "1",
                    "medicinalproduct": "METFORMIN",
                    "openfda": {
                        "generic_name": ["metformin"]
                    },
                },
            ],
            "reaction": [
                {
                    "reactionmeddrapt": "Nausea",
                    "reactionoutcome": "2",
                },
                {
                    "reactionmeddrapt": "Headache",
                    "reactionoutcome": "1",
                },
            ],
        },
    }


def test_normalize_term():
    assert normalize_term("  ATORVASTATIN  ") == "atorvastatin"


def test_identify_target_drugs():
    drug = {
        "openfda": {
            "generic_name": ["atorvastatin"]
        }
    }

    assert identify_target_drugs(drug) == ["ATORVASTATIN"]


def test_classify_drug_role():
    assert classify_drug_role(
        {"drugcharacterization": "1"}
    ) == "PRIMARY_SUSPECT"

    assert classify_drug_role(
        {"drugcharacterization": "2"}
    ) == "CONCOMITANT"


def test_extract_report_drug_matches():
    matches = extract_report_drug_matches(make_report())

    assert len(matches) == 2

    roles = {
        item["target_drug"]: item["drug_role"]
        for item in matches
    }

    assert roles["ATORVASTATIN"] == "CONCOMITANT"
    assert roles["METFORMIN"] == "PRIMARY_SUSPECT"


def test_extract_reactions():
    reactions = extract_reactions(make_report())

    assert len(reactions) == 2
    assert reactions[0]["reaction"] == "Nausea"
    assert reactions[1]["reaction"] == "Headache"


def test_extract_seriousness():
    result = extract_seriousness(make_report())

    assert result["overall"] == "SERIOUS"
    assert result["criteria"]["hospitalization"] is True
    assert result["criteria"]["death"] is False


def test_extract_demographics():
    result = extract_demographics(make_report())

    assert result["age_years_approx"] == 48
    assert result["sex"] == "MALE"


def test_analysis_counts():
    report = make_report()

    # Add a repeated Atorvastatin entry and repeated reaction.
    report["patient"]["drug"].append(
        report["patient"]["drug"][0].copy()
    )
    report["patient"]["reaction"].append(
        report["patient"]["reaction"][0].copy()
    )

    result = analyse_reports([report])

    assert result["reports_processed"] == 1
    assert result["drug_report_counts"]["ATORVASTATIN"] == 1
    assert result["drug_report_counts"]["METFORMIN"] == 1

    # Repeated entries within the same report must not inflate counts.
    assert result["reaction_counts"]["ATORVASTATIN|Nausea"] == 1
    assert result["seriousness_counts"]["ATORVASTATIN|SERIOUS"] == 1

    assert result["sex_counts"]["ATORVASTATIN|MALE"] == 1
    assert result["age_group_counts"]["ATORVASTATIN|45_TO_64"] == 1
    assert result["report_reaction_counts"]["Nausea"] == 1

def test_repeated_report_ids_require_human_review():
    report = make_report()
    repeated_report = report.copy()

    result = analyse_reports([report, repeated_report])

    assert result["reports_processed"] == 2
    assert result["repeated_report_ids"] == 1
    assert result["duplicate_review_required"] is True
    assert result["drug_report_counts"]["ATORVASTATIN"] == 2
    assert "human review" in result["duplicate_handling_note"]
def test_partial_demographic_missingness():
    missing_age = make_report()
    missing_age["safetyreportid"] = "TEST002"
    missing_age["patient"].pop("patientonsetage")
    missing_age["patient"].pop("patientonsetageunit")

    missing_sex = make_report()
    missing_sex["safetyreportid"] = "TEST003"
    missing_sex["patient"]["patientsex"] = "0"

    result = analyse_reports([missing_age, missing_sex])

    assert result["reports_missing_age"] == 1
    assert result["reports_missing_sex"] == 1
    assert result["reports_missing_demographics"] == 0
def test_age_reported_in_hours():
    report = make_report()
    report["patient"]["patientonsetage"] = "8760"
    report["patient"]["patientonsetageunit"] = "805"

    result = extract_demographics(report)

    assert result["age_years_approx"] == 1.0