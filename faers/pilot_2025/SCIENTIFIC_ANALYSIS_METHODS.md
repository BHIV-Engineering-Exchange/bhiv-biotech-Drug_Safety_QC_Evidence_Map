# FAERS 2025 Pilot â€” Scientific Analysis Methods

## 1. Purpose

This document describes the scientific methods used by the FAERS 2025 pilot analysis module.

The pilot focuses on:
- ATORVASTATIN
- METFORMIN
- IBUPROFEN

The reporting period is 1 January 2025 to 31 December 2025, based on the FAERS `receivedate` field.

The analysis is descriptive and intended for pharmacovigilance research and evidence review. It does not establish drug causality, incidence, prevalence, or individual patient risk.

## 2. Data Source

Source: US FDA OpenFDA Drug Adverse Event API.

Endpoint:
https://api.fda.gov/drug/event.json

Target drug matching uses:
- `patient.drug.openfda.generic_name`
- Active substance names, where available.

The pilot uses the configured reporting-date range and target medicine search terms.

## 3. Drug Identification and Matching

The analysis normalizes medicine terms before matching.

Normalization includes:
- Converting text to uppercase.
- Removing surrounding whitespace.
- Handling missing or empty values safely.

Target matching uses conservative exact or prefix-based matching against configured generic names and active substance names.

Brand-name or fuzzy matching is not assumed.

A report may match more than one target medicine. Therefore, medicine-specific report counts must not be added together and interpreted as unique reports without checking overlap.

## 4. Drug Role Classification

The FAERS drug characterization codes are interpreted as follows:

| Code | Classification |
|---|---|
| 1 | Primary suspect |
| 2 | Concomitant |
| 3 | Interacting |
| 4 | Drug not administered |

Drug roles describe the classification recorded in the submitted report. They do not independently establish causality.

## 5. Reaction Analysis

Reaction terms are extracted from the report reaction fields.

Two counting approaches are maintained:

### Report-level reaction counts
Each distinct reaction is counted once per report.

### Drug-reaction co-reporting counts
Reaction terms are counted in association with each matched target medicine.

A reaction reported alongside a medicine does not prove that the medicine caused the reaction.

## 6. Seriousness Classification

The report seriousness field is interpreted as:

| Code | Classification |
|---|---|
| 1 | Serious |
| 2 | Non-serious |
| Other or missing | Unknown |

Seriousness criteria recorded in FAERS may include death, life-threatening events, hospitalization, disability, congenital anomaly, or other medically important conditions.

Seriousness classification reflects the submitted report and is not a clinical causality assessment.

## 7. Demographic Analysis

The module extracts available patient age and sex information.

Sex categories:
- Male
- Female
- Unknown

Age is converted using the age and age-unit fields and grouped into age categories by the analysis module.

Supported FAERS age-unit codes:

| Code | Unit | Conversion to years |
|---|---|---|
| 800 | Decade | Multiply by 10 |
| 801 | Year | Multiply by 1 |
| 802 | Month | Divide by 12 |
| 803 | Week | Divide by 52 |
| 804 | Day | Divide by 365 |
| 805 | Hour | Divide by 8,760 |

Original age values and unit codes are retained alongside approximate converted ages.

Missing age and missing sex are tracked separately.

`reports_missing_demographics` counts reports where both age and sex are missing. It does not mean that reports with only one missing field are excluded.

The age-unit mapping must be checked against the applicable FDA data definitions before production use.

## 8. Data Quality and Duplicate Handling

The module tracks:
- Reports processed.
- Missing report identifiers.
- Missing reaction information.
- Missing age.
- Missing sex.
- Missing both demographic fields.
- Repeated report identifiers.

Repeated report identifiers trigger a human-review indicator.

No automatic deletion, merging, or exclusion of repeated report IDs is performed.

Consequently, counts may include repeated records until a documented human review resolves their status.

## 9. Controlled Validation

The scientific analysis module was tested using a controlled five-record Atorvastatin sample.

The controlled sample is a technical validation fixture, not a representative sample of all 2025 FAERS reports.

The validation checks include:
- Target drug identification.
- Drug role classification.
- Reaction extraction.
- Report-level reaction counting.
- Seriousness classification.
- Demographic extraction.
- Missing demographic tracking.
- Repeated report ID handling.

The controlled sample must not be used to draw population-level safety conclusions.

## 10. Current Controlled Validation Results

The controlled validation processed five reports.

Observed technical results:
- Atorvastatin matched reports: 5.
- Metformin matched reports: 1.
- Ibuprofen matched reports: 0.
- Missing age: 1.
- Missing sex: 1.
- Missing both age and sex: 0.
- Missing report IDs: 0.
- Missing reactions: 0.
- Repeated report IDs: 0.
- Duplicate review required: False.

The API matching total for the Atorvastatin query was 11,028. Only five controlled records were processed; the remaining records have not been retrieved or analysed in this controlled validation.

These results demonstrate module behaviour only. They are not safety findings.

## 11. Scientific Limitations

FAERS is a spontaneous adverse event reporting system.

Important limitations include:
- Reports may be incomplete or contain inaccurate information.
- Reporting does not establish causality.
- Duplicate or follow-up reports may exist.
- Multiple medicines and reactions may appear in one report.
- Demographic information may be missing.
- Reporting frequency is not equivalent to incidence or risk.
- Under-reporting, stimulated reporting, and reporting bias may affect observed patterns.
- A medicine may be listed as concomitant rather than suspect.
- Matching depends on the availability and quality of drug-name information.

No causal conclusions, incidence estimates, or comparative risk claims should be made from raw report counts.

## 12. Reproducibility

The analysis implementation is maintained in:

`scientific_analysis.py`

Focused tests are maintained in:

`tests/test_scientific_analysis.py`

Controlled validation is run using:

`controlled_analysis_validation.py`

The controlled output is saved as:

`scientific_analysis_validation_output.json`

Run the focused tests:

`py -m pytest ".\faers\pilot_2025\tests\test_scientific_analysis.py" -v`

Run the full FAERS regression suite:

`py -m pytest ".\faers\tests" ".\faers\pilot_2025\tests" -q`

Run controlled validation:

`py ".\faers\pilot_2025\controlled_analysis_validation.py"`

## 13. Completion Status

The scientific analysis module has passed its current automated tests and five-record controlled validation.

The full 2025 retrieval and analysis of all three target medicines remain pending explicit approval.

This document describes the current implementation and does not constitute independent scientific review or formal project acceptance.