"""
FAERS 2025 Pilot - Scientific Analysis

Purpose:
- Match reports to approved pilot medicines.
- Classify reported drug roles.
- Extract adverse reactions, seriousness and demographics.
- Prepare descriptive evidence for human review.

This module does not establish causality, incidence or clinical risk.
"""

from collections import Counter
import re
import unicodedata


TARGET_DRUGS = [
    "ATORVASTATIN",
    "METFORMIN",
    "IBUPROFEN",
]


DRUG_ROLE_LABELS = {
    "1": "PRIMARY_SUSPECT",
    "2": "CONCOMITANT",
    "3": "INTERACTING",
    "4": "DRUG_NOT_ADMINISTERED",
}


def normalize_term(value):
    """Standardise text for comparison without changing source evidence."""
    if not isinstance(value, str):
        return ""

    value = unicodedata.normalize("NFKC", value)
    value = re.sub(r"\s+", " ", value.strip())

    return value.casefold()


def get_list(value):
    """Return a list for fields that may contain one or multiple values."""
    if value is None:
        return []

    if isinstance(value, list):
        return value

    return [value]


def get_drug_generic_names(drug):
    """Extract generic names supplied by OpenFDA."""
    openfda = drug.get("openfda") or {}

    names = get_list(openfda.get("generic_name"))

    return [
        name for name in names
        if isinstance(name, str) and name.strip()
    ]


def get_active_substance_names(drug):
    """Extract active-substance names from the report."""
    substance = drug.get("activesubstance") or {}

    name = substance.get("activesubstancename")

    return [
        item for item in get_list(name)
        if isinstance(item, str) and item.strip()
    ]
def matches_target_drug(name, target):
    """
    Match a reported generic or active-substance name
    to an approved pilot medicine.

    Allows salt/formulation text after the medicine name.
    Does not use fuzzy matching.
    """
    normalized_name = normalize_term(name)
    normalized_target = normalize_term(target)

    if not normalized_name or not normalized_target:
        return False

    if normalized_name == normalized_target:
        return True

    return bool(
        re.match(
            r"^" + re.escape(normalized_target) + r"(?:\s|,|\(|$)",
            normalized_name
        )
    )


def identify_target_drugs(drug):
    """
    Identify approved pilot medicines using OpenFDA generic
    names and reported active-substance names.

    Returns the matched target medicines.
    """
    candidate_names = (
        get_drug_generic_names(drug)
        + get_active_substance_names(drug)
    )

    matched = []

    for target in TARGET_DRUGS:
        if any(
            matches_target_drug(name, target)
            for name in candidate_names
        ):
            matched.append(target)

    return matched


def classify_drug_role(drug):
    """Return the reported FAERS drug-characterization category."""
    role = drug.get("drugcharacterization")

    if role is None:
        return "UNKNOWN"

    return DRUG_ROLE_LABELS.get(str(role), "UNKNOWN")


def extract_report_drug_matches(report):
    """
    Extract target-medicine matches from one report.

    Each result retains the reported drug name and role.
    """
    patient = report.get("patient") or {}
    drugs = get_list(patient.get("drug"))

    matches = []

    for drug in drugs:
        if not isinstance(drug, dict):
            continue

        targets = identify_target_drugs(drug)

        for target in targets:
            matches.append({
                "target_drug": target,
                "reported_drug_name": drug.get("medicinalproduct"),
                "drug_role": classify_drug_role(drug),
            })

    return matches
def extract_reactions(report):
    """
    Extract reported MedDRA Preferred Terms from a report.
    Preserve the original reaction wording.
    """
    patient = report.get("patient") or {}
    reactions = get_list(patient.get("reaction"))

    extracted = []

    for reaction in reactions:
        if not isinstance(reaction, dict):
            continue

        term = reaction.get("reactionmeddrapt")

        if isinstance(term, str) and term.strip():
            extracted.append({
                "reaction": term.strip(),
                "outcome": reaction.get("reactionoutcome"),
            })

    return extracted


def extract_seriousness(report):
    """
    Extract the overall seriousness classification and
    individual seriousness criteria reported to FAERS.
    """
    serious_value = str(report.get("serious", "")).strip()

    if serious_value == "1":
        overall = "SERIOUS"
    elif serious_value == "2":
        overall = "NON_SERIOUS"
    else:
        overall = "UNKNOWN"

    criteria_fields = {
        "death": "seriousnessdeath",
        "life_threatening": "seriousnesslifethreatening",
        "hospitalization": "seriousnesshospitalization",
        "disabling": "seriousnessdisabling",
        "congenital_anomaly": "seriousnesscongenitalanomali",
        "other": "seriousnessother",
    }

    criteria = {}

    for label, field in criteria_fields.items():
        value = str(report.get(field, "")).strip()
        criteria[label] = value == "1"

    return {
        "overall": overall,
        "criteria": criteria,
    }


def extract_demographics(report):
    """
    Extract reported patient age and sex.

    Age is converted to years only when the FAERS age-unit
    code is recognised. Original values are retained.
    """
    patient = report.get("patient") or {}

    age_value = patient.get("patientonsetage")
    age_unit = patient.get("patientonsetageunit")
    sex_value = str(patient.get("patientsex", "")).strip()

    sex_mapping = {
        "1": "MALE",
        "2": "FEMALE",
        "0": "UNKNOWN",
    }

    age_years = None

    try:
        age = float(age_value)

        unit_conversions = {
            "800": 10,       # Decade
            "801": 1,        # Year
            "802": 1 / 12,   # Month
            "803": 1 / 52,   # Week
            "804": 1 / 365,  # Day
            "805": 1 / 8760,  # Hour
        }

        if str(age_unit) in unit_conversions and age >= 0:
            age_years = age * unit_conversions[str(age_unit)]

    except (TypeError, ValueError):
        pass

    return {
        "age_original": age_value,
        "age_unit_original": age_unit,
        "age_years_approx": age_years,
        "sex_code_original": patient.get("patientsex"),
        "sex": sex_mapping.get(sex_value, "UNKNOWN"),
    }
def analyse_reports(reports):
    """
    Generate descriptive FAERS evidence summaries.

    Counts are report-based, not patient incidence or risk.
    Repeated drug and reaction entries within one report
    are counted only once for the relevant category.
    """
    drug_report_counts = Counter()
    drug_role_counts = Counter()
    reaction_counts = Counter()
    report_reaction_counts = Counter()
    seriousness_counts = Counter()
    sex_counts = Counter()
    age_group_counts = Counter()

    reports_processed = 0
    reports_missing_id = 0
    reports_missing_demographics = 0
    reports_missing_age = 0
    reports_missing_sex = 0
    reports_missing_reactions = 0

    seen_report_ids = set()
    repeated_report_ids = 0

    for report in reports:
        if not isinstance(report, dict):
            continue

        reports_processed += 1

        report_id = str(report.get("safetyreportid", "")).strip()

        if not report_id:
            reports_missing_id += 1
        elif report_id in seen_report_ids:
            repeated_report_ids += 1
        else:
            seen_report_ids.add(report_id)

        matches = extract_report_drug_matches(report)
        reactions = extract_reactions(report)
        seriousness = extract_seriousness(report)
        demographics = extract_demographics(report)

        if not reactions:
            reports_missing_reactions += 1

        if demographics["age_years_approx"] is None:
            reports_missing_age += 1

        if demographics["sex"] == "UNKNOWN":
            reports_missing_sex += 1

        if (
            demographics["age_years_approx"] is None
            and demographics["sex"] == "UNKNOWN"
        ):
            reports_missing_demographics += 1

        # Count each matched medicine once per report.
        matched_drugs = {
            item["target_drug"] for item in matches
        }

        for drug in matched_drugs:
            drug_report_counts[drug] += 1

        # Preserve reported roles without treating them as causality.
        roles_by_drug = {}

        for item in matches:
            roles_by_drug.setdefault(
                item["target_drug"], set()
            ).add(item["drug_role"])

        for drug, roles in roles_by_drug.items():
            for role in roles:
                drug_role_counts[(drug, role)] += 1

        # Count each unique reaction once per report.
        unique_reactions = {
            normalize_term(item["reaction"]): item["reaction"]
            for item in reactions
        }

        for reaction in unique_reactions.values():
            report_reaction_counts[reaction] += 1

        # Record medicine-reaction co-reporting separately.
        # This does not establish causality.
        for drug in matched_drugs:
            for reaction in unique_reactions.values():
                reaction_counts[(drug, reaction)] += 1

        # Seriousness is counted once for each report-medicine pair.
        for drug in matched_drugs:
            seriousness_counts[
                (drug, seriousness["overall"])
            ] += 1

        # Demographics are counted once per report-medicine pair.
        for drug in matched_drugs:
            sex_counts[(drug, demographics["sex"])] += 1

            age = demographics["age_years_approx"]

            if age is None:
                age_group = "UNKNOWN"
            elif age < 18:
                age_group = "UNDER_18"
            elif age < 45:
                age_group = "18_TO_44"
            elif age < 65:
                age_group = "45_TO_64"
            else:
                age_group = "65_AND_ABOVE"

            age_group_counts[(drug, age_group)] += 1

    return {
        "analysis_status": "COMPLETED",
        "reports_processed": reports_processed,
        "reports_missing_id": reports_missing_id,
        "repeated_report_ids": repeated_report_ids,
        "duplicate_review_required": repeated_report_ids > 0,
        "duplicate_handling_note": (
            "Repeated report IDs are flagged for human review. "
            "No automatic deletion, merging, or exclusion is performed."
        ),
        "reports_missing_demographics": reports_missing_demographics,
        "reports_missing_age": reports_missing_age,
        "reports_missing_sex": reports_missing_sex,
        "reports_missing_reactions": reports_missing_reactions,
        "drug_report_counts": dict(drug_report_counts),
        "drug_role_counts": {
            f"{drug}|{role}": count
            for (drug, role), count in drug_role_counts.items()
        },
        "report_reaction_counts": dict(report_reaction_counts),
        "reaction_counts": {
            f"{drug}|{reaction}": count
            for (drug, reaction), count in reaction_counts.items()
        },
        "seriousness_counts": {
            f"{drug}|{status}": count
            for (drug, status), count in seriousness_counts.items()
        },
        "sex_counts": {
            f"{drug}|{sex}": count
            for (drug, sex), count in sex_counts.items()
        },
        "age_group_counts": {
            f"{drug}|{age_group}": count
            for (drug, age_group), count in age_group_counts.items()
        },
        "interpretation_note": (
            "Descriptive spontaneous-report counts only. "
            "They do not establish incidence, risk, or causality."
        ),
    }
