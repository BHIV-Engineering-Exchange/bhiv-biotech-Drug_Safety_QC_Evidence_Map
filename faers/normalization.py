"""
FAERS Drug and Reaction Normalization

Purpose:
Normalize reported drug and reaction terms while preserving
their original values.

No clinical interpretation or drug-event causality
is performed.
"""

import unicodedata


def normalize_term(value):
    """
    Normalize text without changing its clinical meaning.

    Operations:
    - Unicode normalization
    - Leading/trailing whitespace removal
    - Repeated whitespace reduction
    - Case normalization

    Original values must be preserved separately.
    """

    if not isinstance(value, str):
        return None

    normalized = unicodedata.normalize("NFKC", value)
    normalized = " ".join(normalized.split())

    if not normalized:
        return None

    return normalized.casefold()


def normalize_faers_report(report):
    """
    Extract and normalize drug and reaction terms
    from one FAERS report.

    Drug and reaction lists remain separate.
    No drug-reaction association is inferred.
    """

    if not isinstance(report, dict):
        raise ValueError("Report must be a dictionary.")

    patient = report.get("patient")

    review_flags = []

    if not isinstance(patient, dict):
        return {
            "report_id": report.get("safetyreportid"),
            "drugs": [],
            "reactions": [],
            "review_required": True,
            "review_flags": ["MISSING_OR_INVALID_PATIENT_DATA"]
        }

    raw_drugs = patient.get("drug", [])
    raw_reactions = patient.get("reaction", [])

    if not isinstance(raw_drugs, list):
        raw_drugs = []
        review_flags.append("INVALID_DRUG_LIST")

    if not isinstance(raw_reactions, list):
        raw_reactions = []
        review_flags.append("INVALID_REACTION_LIST")

    normalized_drugs = []

    for drug in raw_drugs:
        if not isinstance(drug, dict):
            review_flags.append("INVALID_DRUG_ENTRY")
            continue

        original_name = drug.get("medicinalproduct")
        normalized_name = normalize_term(original_name)

        if normalized_name is None:
            review_flags.append("MISSING_OR_INVALID_DRUG_NAME")

        normalized_drugs.append({
            "original_term": original_name,
            "normalized_term": normalized_name,
            "drug_characterization": drug.get("drugcharacterization"),
            "drug_indication": drug.get("drugindication")
        })

    normalized_reactions = []

    for reaction in raw_reactions:
        if not isinstance(reaction, dict):
            review_flags.append("INVALID_REACTION_ENTRY")
            continue

        original_term = reaction.get("reactionmeddrapt")
        normalized_term_value = normalize_term(original_term)

        if normalized_term_value is None:
            review_flags.append("MISSING_OR_INVALID_REACTION_TERM")

        normalized_reactions.append({
            "original_term": original_term,
            "normalized_term": normalized_term_value
        })

    if not normalized_drugs:
        review_flags.append("NO_USABLE_DRUG_TERMS")

    if not normalized_reactions:
        review_flags.append("NO_USABLE_REACTION_TERMS")

    return {
        "report_id": report.get("safetyreportid"),
        "drugs": normalized_drugs,
        "reactions": normalized_reactions,
        "review_required": bool(review_flags),
        "review_flags": review_flags
    }