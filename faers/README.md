# FAERS Drug Safety Module

## 1. Purpose

This module retrieves and analyzes publicly available adverse event reports from the FDA OpenFDA API.

It is implemented as an independent component within the existing Drug Safety QC Evidence Map repository.

## 2. Data Source

- Source: FDA OpenFDA
- API endpoint: https://api.fda.gov/drug/event.json
- Dataset: FDA Adverse Event Reporting System (FAERS)
- Retrieval method: Public API
- Retrieval: Bounded and reproducible
- HTTP requests use Python standard-library functionality.

## 3. Implemented Components

| Component | Responsibility |
|---|---|
| ingestion.py | Retrieve bounded FAERS data from OpenFDA |
| normalization.py | Normalize reported drug and reaction terms while preserving original values |
| version_handling.py | Identify report versions and potential duplicate references |
| analysis.py | Generate descriptive reporting aggregates |
| review_flags.py | Identify records requiring human review |
| pipeline.py | Connect ingestion, normalization, version handling, analysis and review |
| tests/test_faers_modules.py | Automated module tests |

## 4. Running the Pipeline

From the repository root, run:

    py -c "from faers.pipeline import run_faers_pipeline; print(run_faers_pipeline(limit=10))"

The pipeline retrieves a bounded batch of reports and generates descriptive analysis and human-review flags.

The default output location is:

    faers/output/faers_analysis_output.json

A smaller test run can be executed using:

    py -c "from faers.pipeline import run_faers_pipeline; print(run_faers_pipeline(limit=3))"

## 5. Output Contents

The generated JSON output includes:

- Pipeline execution status.
- FDA source and retrieval metadata.
- Normalized report information.
- Report version and duplicate-reference metadata.
- Drug and reaction reporting frequencies.
- Human-review queue.
- Scientific and interpretation limitations.

Full raw reports are not included in the main analysis output. The separate faers/output/raw_openfda_evidence.json artifact preserves the raw API response text and retrieval metadata for reproducibility.

## 6. Data Integrity

The module preserves:
- Original report identifiers.
- Report version information when available.
- Original drug and reaction terms.
- Normalized drug and reaction terms.
- Source and retrieval metadata.
- Transformation and review information.

Potential duplicates and version relationships are flagged rather than silently deleted or merged.

OpenFDA provides the latest available report version through this endpoint; complete historical version tracking is not implemented.

## 7. Automated Testing

Run the FAERS-specific tests:

    py -m pytest .\faers\tests\test_faers_modules.py -v

Run the complete repository test suite:

    py -m pytest -q --import-mode=importlib

Latest verification:
- FAERS automated tests: 20 passed, 4 subtests passed.
- Complete repository tests in the original repository: 59 passed, 4 subtests passed.
- Latest clean GitHub snapshot: 82 passed, 4 subtests passed, verified against commit 449072607ccac1bc31c0d27a89fc7bcebeabd43b; GitHub Actions checks succeeded.
- Historical clean-clone verification: 71 repository tests passed; this snapshot has not been rerun against the latest corrected state. Pipeline execution completed using three live OpenFDA reports.

## 8. Safety and Scientific Limitations

- FAERS reports do not establish causality.
- Report counts do not represent incidence or risk.
- Reporting frequency does not establish drug safety or effectiveness.
- Reports may contain incomplete, duplicated or inaccurate information.
- A reported event is not automatically a confirmed adverse drug reaction.
- Drug-event associations must not be assumed from co-occurrence alone.
- Drug and reaction frequencies are calculated separately.
- Human review is required for interpretation.
- No automated clinical or regulatory decisions are made.

## 9. Development Status

Producer-side FAERS module implementation and automated testing are completed. Independent verification and formal sprint acceptance remain pending.

The integrated pipeline has been executed successfully using three live OpenFDA reports.

Historical verification: the original repository test suite previously passed 48 tests, and a separate clean-clone snapshot passed 71 tests using the verified importlib collection mode. These are historical results; the clean clone has not been rerun against the latest corrected state. The latest original-repository result is documented above.

Latest implementation commit:
- Commit: 449072607ccac1bc31c0d27a89fc7bcebeabd43b
- Two GitHub Actions runs on this commit succeeded: 52286454415 and 52286447854.

Outstanding review and acceptance:
- Independent H-01 to H-07 verification report: pending.
- Final H-03 and H-04 closure: pending reviewer confirmation.
- Formal sprint acceptance: pending.
- Successful tests and CI checks do not constitute independent review or formal acceptance.
This module does not modify the existing approved evidence schema or existing Day 2/Day 3 workflow.

Further integration or shared-contract changes require authorization from the designated project authority.



