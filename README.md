# Drug Safety & QC Evidence Mapping Foundation

## Project Overview

This project is a beginner-level research and software-development foundation for organizing drug-safety, pharmacovigilance, laboratory quality-control (QC), and evidence-validation information.

It demonstrates how evidence records can be structured, normalized, validated, matched, checked for potential duplicates and conflicts, and flagged for human review.

The project combines an original Python-based Drug Safety Evidence Tracker with a Day 2 local evidence-normalization and integration workflow.

**Important:** The supplied dataset contains synthetic demonstration records created using ChatGPT. It is not an independently authenticated external clinical or regulatory dataset.

---

## Project Objectives

1. Understand pharmacovigilance and drug-safety concepts.
2. Understand the difference between adverse events and adverse drug reactions.
3. Study safety-signal identification and evidence review.
4. Understand laboratory QC principles relevant to drug-safety evidence.
5. Organize evidence using structured records.
6. Demonstrate data validation and evidence provenance.
7. Develop a Python-based Drug Safety Evidence Tracker.
8. Implement CSV-to-JSON normalization.
9. Demonstrate duplicate and conflict detection.
10. Implement drug matching and human-review flagging.
11. Test the software and document its limitations.

---

## Important Scientific Principles

The project maintains the following distinctions:

```text
Reported Adverse Event
≠
Confirmed Adverse Drug Reaction
```

```text
Safety Signal
≠
Proof of Causality
```

```text
Structural Validation
≠
Authentication of Evidence
```

```text
Human Review Flag
≠
Clinical Conclusion
```

A record passing software validation does not establish that its underlying information is genuine, scientifically verified, or clinically meaningful.

---

## Project Scope

The project covers:

- Pharmacovigilance and drug safety.
- Adverse events and adverse drug reactions.
- Safety signals and evidence review.
- Medication-error reporting.
- Drug-quality complaints.
- Laboratory quality control.
- Evidence validation and provenance.
- Structured evidence records.
- Duplicate and conflict detection.
- Drug/product matching.
- Human-review requirements.
- Data integrity and documentation.

---

## Non-Goals

This project does not:

- Diagnose patients.
- Recommend treatment.
- Make clinical decisions.
- Automatically establish drug-event causality.
- Replace pharmacovigilance professionals.
- Replace laboratory QC investigations.
- Perform laboratory experiments.
- Authenticate synthetic demonstration records.
- Establish regulatory approval or production readiness.

---

# Implementation Components

## 1. Original Drug Safety Evidence Tracker

Main file:

```text
drug_safety_tracker.py
```

The tracker supports:

- Loading a CSV evidence file.
- Searching by drug/product.
- Filtering by evidence type.
- Filtering by validation status.
- Displaying evidence information.
- Producing structured JSON output.

## 2. Day 2 Evidence Normalization

Main file:

```text
normalization/normalize_evidence.py
```

The normalizer:

- Checks required CSV headers.
- Validates human-review flags.
- Validates dates.
- Maps existing CSV fields into the canonical evidence structure.
- Adds provenance information.
- Calculates the SHA-256 fingerprint of the input CSV.
- Produces normalized JSON output.

The SHA-256 fingerprint identifies the exact file contents. It does not authenticate the original source or prove the accuracy of the records.

## 3. Evidence Integration

Main file:

```text
integration/evidence_integration.py
```

The integration adapter demonstrates:

- Loading normalized JSON records.
- Structural evidence validation.
- Drug/product matching.
- Duplicate detection.
- Conflict detection.
- Human-review flagging.
- Preservation of original canonical records.
- Structured JSON output.

## 4. Additional Processing Modules

| Module | Purpose |
|---|---|
| `validation/` | Evidence-record validation |
| `matching/` | Drug/product matching |
| `duplicates/` | Potential duplicate detection |
| `conflicts/` | Potential conflicting-evidence detection |
| `review/` | Human-review requirements |
| `schema/` | Canonical evidence schema |

---
## 5. FAERS Drug Safety Module

The repository also contains a separate FAERS module under `faers/`.

This module retrieves a bounded set of publicly available adverse-event reports from the FDA OpenFDA API.

### Implemented capabilities

- Bounded public OpenFDA data retrieval.
- Drug and reaction term normalization while preserving original values.
- Report-version and potential duplicate-reference handling.
- Descriptive drug and reaction reporting frequencies.
- Human-review flags.
- Preservation of raw API response and retrieval metadata.
- Automated tests for FAERS components.

### Run the FAERS pipeline

From the repository root:

```powershell
py -c "from faers.pipeline import run_faers_pipeline; print(run_faers_pipeline(limit=10))"
```

Default analysis output:

`faers/output/faers_analysis_output.json`

Raw API evidence:

`faers/output/raw_openfda_evidence.json`

### FAERS testing

Run FAERS-specific tests:

```powershell
py -m pytest .\faers\tests\test_faers_modules.py -v
```

Run the complete repository test suite:

```powershell
py -m pytest -q --import-mode=importlib
```

### FAERS verification status

Latest documented results:

- FAERS tests: 20 passed, 4 subtests passed.
- Local full repository tests: 59 passed, 4 subtests passed.
- Clean GitHub snapshot: 82 passed, 4 subtests passed.
- Two GitHub Actions runs on commit `449072607ccac1bc31c0d27a89fc7bcebeabd43b` succeeded.

These results apply to their respective tested snapshots.

### Outstanding review and integration limitations

- Independent FAERS H-01 to H-07 verification report remains pending.
- H-03 and H-04 require further verification.
- Formal sprint acceptance remains pending.
- Receiver-side mapping approval remains pending.
- The proposed `REAL_WORLD` data-origin value has an unresolved receiver compatibility blocker.
- No receiver schema modification or integration adapter implementation is authorized.

Passing tests and successful CI checks do not establish independent verification, formal acceptance, clinical causality, or regulatory conclusions.

---
# Requirements

You need:

- Python 3.
- PowerShell or another command-line terminal.
- The project files.
- pytest for running the automated test suite.

The commands below use `py`, which was verified in the development environment.

---

# How to Run the Original Tracker

Open PowerShell in the project directory.

Example:

```powershell
py .\drug_safety_tracker.py --file .\sample_data\evidence_records.csv --drug "Drug A"
```

### Available options

```text
--file
--drug
--evidence-type
--status
--json
```

To see all options:

```powershell
py .\drug_safety_tracker.py --help
```

---

# How to Run the Day 2 Workflow

## Step 1: Normalize the CSV file

Run:

```powershell
py .\normalization\normalize_evidence.py --input .\sample_data\evidence_records.csv --output .\evidence_packet\day2_provenance_validation.json
```

Expected processing summary:

```text
Normalization completed successfully.
Input records: 10
Normalized records: 10
```

## Step 2: Run the integration workflow

The integration adapter exposes a Python function rather than a command-line interface for selecting input and output files.

Run the following verified command:

```powershell
py -c "from integration.evidence_integration import integrate_evidence, save_output; r = integrate_evidence('evidence_packet/day2_provenance_validation.json', 'Drug A'); save_output(r, 'evidence_packet/day2_integrated_evidence_output.json'); print('Records:', r['record_count']); print('Validation results:', len(r['validation_results'])); print('Duplicates:', len(r['duplicate_results'])); print('Conflicts:', len(r['conflict_results'])); print('Human review items:', len(r['human_review_results'])); print('Matching:', r['matching']['match_status'])"
```

The integrated output is saved to:

```text
evidence_packet/day2_integrated_evidence_output.json
```

The standalone execution of the integration script uses its own default input and output paths. The command above is used to process the Day 2 evidence packet.

---

# Verified Day 2 Processing Results

The recorded Day 2 workflow produced:

| Processing item | Result |
|---|---:|
| Input records | 10 |
| Normalized records | 10 |
| Structural validation results | 10 |
| Invalid records | 0 |
| Duplicate relationships detected | 0 |
| Conflict relationships detected | 0 |
| Human-review items | 9 |
| Drug A matching | EXACT_MATCH |

### Original evidence-status distribution

| Evidence status | Records |
|---|---:|
| Validated | 5 |
| Needs Review | 1 |
| Incomplete | 2 |
| Unverified | 1 |
| Conflicting | 1 |
| **Total** | **10** |

The structural validation results indicate that the records passed the implemented software checks. They do not establish source authenticity or scientific validity.

The original evidence statuses and review requirements are retained for further assessment.

---

# Sample Dataset and Data Authenticity

The input file is:

```text
sample_data/evidence_records.csv
```

The supplied CSV contains 10 synthetic demonstration records created using ChatGPT.

It is not an original external dataset and has not been independently authenticated against:

- FAERS/AEMS.
- PubMed.
- DailyMed.
- ClinicalTrials.gov.
- Laboratory source documents.
- Other original source records.

Consequently:

- Source labels demonstrate the intended data structure.
- They do not prove that external records were retrieved.
- The data must not be represented as verified real-world evidence.
- Integration results demonstrate software processing, not clinical findings.

No identifiable patient information is included in the supplied demonstration dataset.

---

# Testing

The latest automated test results are documented in:

```text
TEST_RESULTS.md
```

Run the complete test suite using:

```powershell
py -m pytest -v
```

The latest recorded test verification:

```text
39 tests collected
39 passed
```

The tests cover:

- Evidence validation.
- CSV header validation.
- Date validation.
- Human-review flag validation.
- SHA-256 fingerprint calculation.
- Drug/product matching.
- Duplicate detection.
- Conflict detection.
- Human-review requirements.
- Integration behaviour.
- Preservation of canonical records.

A successful software test does not prove drug-event causality or clinical validity.

---

# Documentation

| File | Purpose |
|---|---|
| `README.md` | Project overview and execution instructions |
| `ARCHITECTURE.md` | Project architecture |
| `RESEARCH_REPORT.md` | Research foundation |
| `DATA_SOURCE_REGISTRY.md` | Studied information sources and limitations |
| `QC_EVIDENCE_MAP.md` | Laboratory QC evidence workflow |
| `EVIDENCE_VALIDATION_MODEL.md` | Evidence-validation model |
| `LEARNING_NOTES.md` | Learning concepts and notes |
| `INTEGRATION.md` | Integration workflow and contract |
| `TEST_RESULTS.md` | Automated test results |
| `REVIEW_PACKET.md` | Consolidated project review |
| `CURRENT_STATE.md` | Project status |
| `CHANGELOG.md` | Development changes |
| `HANDOVER.md` | Handover information |
| `CODE_PACKET_INDEX.md` | Code and evidence packet index |
| `FINAL_REQUIREMENT_AUDIT.md` | Final requirement verification |

---

# Evidence Packet

The `evidence_packet/` directory contains selected implementation and verification artifacts, including:

```text
evidence_packet/
├── day2_baseline_normalized.json
├── day2_date_validation_test.json
├── day2_header_validation_test.json
├── day2_integrated_evidence_output.json
├── day2_provenance_validation.json
├── day2_strict_flag_validation.json
├── TEST_RESULTS.md
├── review_packet.md
├── api_samples/
├── code_packet/
├── deployment_proof/
└── runtime_logs/
```

These files document the available local implementation and supporting materials. The presence of an API-sample or deployment-proof directory does not establish live API connectivity or production deployment.

---

# Evidence Validation Categories

The project uses simplified evidence categories:

- **Validated:** Passed the implemented project-level validation checks.
- **Needs Review:** Requires further review.
- **Incomplete:** Important information is missing.
- **Unverified:** Has not been sufficiently verified.
- **Conflicting:** Contains information that cannot currently be reconciled.

These are project-level categories and do not replace formal clinical or regulatory classifications.

---

# Public Information Sources Studied

The research component considers examples of public information sources:

- FDA FAERS.
- OpenFDA.
- DailyMed.
- FDA Drug Safety Communications.
- WHO pharmacovigilance resources.
- PubMed.
- ClinicalTrials.gov.
- EMA safety information.
- ICH guidelines.

These sources provide different types of information and have different evidence limitations.

Their inclusion in the research does not mean that the current local workflow retrieves live records from them.

---

# Laboratory QC Component

The laboratory QC research component covers:

- Sample identification and integrity.
- Instrument calibration.
- Reference standards and controls.
- Replicates and measurement uncertainty.
- Out-of-specification results.
- Out-of-trend results.
- Deviations.
- Equipment maintenance.
- Data integrity and audit trails.
- Result approval and review.
- Batch/lot traceability.

Applicable validated methods, specifications, and regulatory standards should define laboratory acceptance criteria. The project does not invent regulatory limits.

---

# Data Integrity and Evidence Provenance

Data integrity involves maintaining accurate, complete, reliable, and traceable information throughout its lifecycle.

Evidence provenance records information about the origin and processing of evidence, including:

- Original source.
- Original evidence identifier.
- Source version.
- Ingestion timestamp.
- Transformation path.

The current workflow records provenance for the supplied CSV transformation. It does not independently authenticate the underlying source documents.

---

# Known Limitations

The project is a learning prototype.

Current limitations include:

- Synthetic demonstration dataset.
- No live external regulatory database connectivity in the demonstrated Day 2 workflow.
- No established live BHIV runtime integration.
- No production deployment.
- Simplified validation rules.
- Rule-based duplicate and conflict detection.
- Exact normalized drug matching rather than advanced fuzzy matching.
- No automatic clinical causality assessment.
- No formal statistical safety-signal detection.
- No automatic clinical or regulatory decisions.

Human scientific, pharmacovigilance, laboratory, and QA/QC review remains necessary.

---

# Future Improvements

Potential future development includes:

## Data Improvements
- Additional evidence fields.
- Improved source verification.
- Evidence version tracking.
- Standardized terminology.
- Improved missing-data validation.

## Pharmacovigilance Improvements
- Source-specific evidence validation.
- More advanced signal-detection methods.
- Literature evidence integration.
- Structured support for expert causality assessment.

## QC Improvements
- Batch/lot traceability.
- Equipment calibration records.
- OOS/OOT investigation support.
- Audit-trail functionality.

## Software Improvements
- Database storage.
- Graphical user interface.
- Role-based review.
- Improved audit logging.
- Additional automated tests.
- Approved external data connectors.

---

# Final Principle

The central principle of this project is:

```text
Structured Evidence
+
Data Integrity
+
Evidence Provenance
+
Automated Checks
+
Human Oversight
```

However:

```text
Structured Evidence
+
Automated Checks
≠
Automatic Scientific or Clinical Truth
```

Scientific interpretation, appropriate source verification, traceability, and human review remain essential.

---

# Author

**Shravani Jambhulkar**  
Fourth-Year B.Pharmacy Student

Project Area:

**Pharmacovigilance | Drug Safety | Laboratory QC | Evidence Validation**