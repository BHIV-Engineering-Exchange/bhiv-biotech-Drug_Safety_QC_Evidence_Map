# FAERS 2025 Drug Safety Pilot

## 1. Project Overview

This module supports reproducible retrieval and quality assessment of publicly available adverse event reports from the US FDA Adverse Event Reporting System (FAERS), through the OpenFDA Drug Event API.

The pilot focuses on retrieving reports received during calendar year 2025 for three approved medicines:

- Atorvastatin
- Metformin
- Ibuprofen

The objective is to establish traceable adverse-event reporting evidence for subsequent research and human review.

## 2. Data Source

**Source:** FDA OpenFDA Drug Event API  
**Endpoint:** https://api.fda.gov/drug/event.json

**Reporting date field:** `receivedate`

**Approved date range:**

`receivedate:[20250101 TO 20251231]`

The medicine search field is:

`patient.drug.openfda.generic_name`

## 3. Approved Pilot Scope

| Medicine | Expected matching reports |
|---|---:|
| ATORVASTATIN | 11,028 |
| METFORMIN | 25,635 |
| IBUPROFEN | 15,798 |
| Total | 52,461 |

These are observed API matching totals, not unique patients or incidence estimates. Records may overlap between medicine searches.

API totals and availability may change. Runtime retrieval metadata must be retained and reviewed.

## 4. Retrieval Configuration

The approved configuration is maintained in `config.json`.

Key parameters:

- Page size: 500
- Maximum API page limit: 1,000
- Maximum skip: 25,000
- Request timeout: 60 seconds
- Maximum retries: 3
- Exponential backoff: 2 seconds base interval

The retrieval module validates pagination and refuses to silently proceed when the API skip limit prevents complete retrieval.

## 5. Module Structure

| File or folder | Purpose |
|---|---|
| `config.json` | Approved pilot configuration |
| `retrieval.py` | API retrieval, pagination, retry handling and raw evidence storage |
| `quality_checks.py` | Data-quality and retrieval-metadata audits |
| `controlled_retrieval_runner.py` | Reproducible limited retrieval test |
| `tests/` | Automated pilot tests |
| `controlled_test_20261231/` | Five-record controlled Atorvastatin evidence package |

## 6. Evidence Integrity

Raw API response text is retained with retrieval metadata.

SHA-256 checksums are generated for raw response content and maintained in the controlled-test evidence manifest.

The controlled-test package contains:

- Raw Atorvastatin API response
- Retrieval summary
- Original quality audit
- Corrected quality audit
- SHA-256 manifest

The controlled test retrieved five records out of the observed 11,028 matching records. It is intentionally incomplete and must not be interpreted as a completed dataset.

## 7. Quality and Safety Safeguards

The module is designed to:

- Preserve original report identifiers and version information.
- Retain duplicate-reference metadata.
- Flag potential duplicate references for human review.
- Preserve missing values.
- Detect inconsistent retrieval totals and page metadata.
- Prevent accidental overwriting of existing evidence.
- Preserve successfully retrieved pages when a later request fails.
- Avoid automatically deleting or merging reports.

Quality flags indicate review requirements, not confirmed errors or clinical conclusions.

## 8. Scientific Interpretation Limitations

FAERS is a spontaneous adverse-event reporting system.

Its reports:

- Do not establish that a medicine caused an adverse event.
- Cannot independently establish incidence or absolute risk.
- May contain incomplete, duplicate or conflicting information.
- May include multiple medicines and reactions in one report.
- Are not necessarily representative of Indian patients.

Any subsequent analysis must distinguish reporting patterns from clinical causality and risk.

Human review is required wherever quality flags or ambiguous evidence are identified.

## 9. Testing

Run the FAERS and pilot test suites from the repository root:

`py -m pytest .\faers\tests .\faers\pilot_2025\tests -q`

Latest recorded result:

**55 passed, 4 subtests passed.**

These results demonstrate automated test success for the reviewed implementation. They do not constitute formal scientific or platform acceptance.

## 10. Current Project Status

**Status: PRE-RETRIEVAL TECHNICAL AUDIT COMPLETED — BULK RETRIEVAL NOT STARTED**

The five-record controlled test has been completed and its evidence package verified.

Full retrieval for all three medicines has not started.

Bulk retrieval must only begin after the required approval and final readiness confirmation.

## 11. Governance

This module supports drug-safety evidence retrieval and quality assessment. It does not independently make clinical decisions, determine causality, or replace pharmacovigilance expert review.

All source evidence, retrieval metadata, quality findings and human-review requirements should remain traceable throughout subsequent analysis.