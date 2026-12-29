# Drug Safety Evidence Integration Contract

## 1. Purpose

This document describes the implemented Drug Safety Evidence Integration capability, its processing workflow, input/output structure, provenance requirements, and authority boundaries.

The capability integrates existing local Drug Safety and QC modules into a structured evidence-processing workflow.

It is independently executable and testable. Live integration with the wider BHIV Biotech runtime has not been established.

---

## 2. Implemented Integration Flow

The current processing workflow is:

```text
Existing CSV Evidence Dataset
          |
          v
CSV Header and Input Validation
          |
          v
Canonical Evidence Normalization
          |
          v
Provenance and File Fingerprint
          |
          v
Normalized JSON Input
          |
          v
Integration Adapter
          |
          v
Structural Validation
          |
          v
Duplicate Detection
          |
          v
Conflict Detection
          |
          v
Drug/Product Matching
          |
          v
Human Review Flagging
          |
          v
Structured JSON Output
```

The integration adapter uses compatibility mappings to process canonical evidence records through existing project modules while preserving the original canonical records.

---

## 3. Inputs

The current workflow uses:

```text
sample_data/evidence_records.csv
```

The CSV is processed by:

```text
normalization/normalize_evidence.py
```

The resulting normalized JSON is supplied to:

```text
integration/evidence_integration.py
```

The canonical evidence representation includes:

- Evidence ID
- Source
- Source Organisation
- Evidence Type
- Drug/Product Identifier
- Observation
- Date
- Population/Context
- Measurement/Result
- Supporting Documentation
- Evidence Provenance
- Evidence Quality
- Validation Status
- Limitations
- Reviewer Action
- Human Review Flag

The canonical schema is maintained in:

```text
schema/canonical_schema.json
```

Current schema version:

```text
1.0.0
```

---

## 4. Source and Provenance Requirements

Each normalized record preserves provenance information, including:

- Original source
- Original evidence identifier
- Ingestion timestamp
- Source version field
- Transformation path

The transformation path currently records:

```json
[
  "existing_csv",
  "field_mapping",
  "canonical_normalization"
]
```

The normalizer calculates a SHA-256 fingerprint of the input CSV.

The fingerprint is recorded in the provenance source-version field using the input filename and hash.

Important distinction:

The SHA-256 fingerprint identifies the exact input file contents. It does not authenticate the source or establish the scientific validity of the evidence.

The transformation process must preserve the original source identity and canonical evidence information.

---

## 5. Normalized Output

The canonical representation distinguishes:

### Observation

The observation recorded in the supplied evidence dataset.

### Evidence Quality

The quality category assigned to the record.

### Validation Status

The supplied evidence status, such as Validated, Incomplete, Unverified, Conflicting, or Needs Review.

### Structural Validation Result

The result of checking whether a record satisfies the implemented structural requirements.

### Human Review State

Whether additional review is required.

These states are separate.

A structurally valid record is not necessarily scientifically verified.

---

## 6. Drug/Product Matching

The current matching module is:

```text
matching/drug_matcher.py
```

It uses deterministic exact matching after case and whitespace normalization.

Supported outcomes include:

- EXACT_MATCH
- UNMATCHED
- AMBIGUOUS_MATCH, where supported by the matching implementation

The matcher does not currently provide comprehensive fuzzy matching, brand/generic resolution, salt matching, formulation matching, or strength matching.

Example:

```text
Drug A
```

must not automatically match:

```text
Drug AB
```

A partial query such as:

```text
Drug
```

must not silently establish product identity.

The matching implementation requires further development before it can be considered a comprehensive drug-identity resolution system.

---

## 7. Duplicate Handling

The current module is:

```text
duplicates/detect_duplicates.py
```

Implemented duplicate checks include:

- Duplicate evidence identifiers
- Same source and source identifier
- Similar or identical drug/product and observation content

Duplicate findings are flagged for review.

The system does not automatically delete or merge original evidence records.

A content-based duplicate flag indicates a possible relationship, not proof that two records represent the same underlying event.

---

## 8. Conflict Handling

The current module is:

```text
conflicts/detect_conflicts.py
```

Conflict detection compares records using the implemented deterministic rules.

Current checks include explicitly opposing observations within records with comparable drug/product identifiers and evidence types.

Examples include:

```text
Signal present
Signal not observed
```

A detected conflict may generate:

```text
OBSERVATION_CONFLICT
```

The system preserves the original records and does not determine which scientific observation is correct.

The current rule-based implementation may miss conflicts expressed using different terminology or scientific context.

---

## 9. Validation

The current validation module checks structural and data-quality conditions.

Examples include:

- Missing required fields
- Missing evidence identifiers
- Missing source information
- Missing drug/product identifiers
- Missing observations
- Invalid evidence types
- Invalid validation statuses
- Missing provenance
- Empty datasets

The normalizer additionally checks:

- Required CSV headers
- Human-review flag values
- Date format
- Input file availability

Human-review flag values are restricted to:

```text
Yes
No
```

Dates must follow:

```text
YYYY-MM-DD
```

Structural validation does not establish source authenticity, scientific accuracy, clinical causality, or medicine safety.

---

## 10. Human Review

The current human-review functionality is implemented through:

```text
review/human_review.py
```

The integration adapter also preserves source-level review flags and adds review reasons based on evidence validation status.

Review reasons may include:

- SOURCE_RECORD_REVIEW_FLAG
- EVIDENCE_STATUS_NEEDS_REVIEW
- EVIDENCE_STATUS_INCOMPLETE
- EVIDENCE_STATUS_UNVERIFIED
- EVIDENCE_STATUS_CONFLICTING
- Validation-related review
- Duplicate-related review
- Matching-related review

The Day 2 integration execution produced:

```text
Records processed: 10
Human review items: 9
```

Review flags indicate that additional examination is required.

They do not confirm safety, causality, or clinical significance.

---

## 11. Integration Output

The integration adapter is:

```text
integration/evidence_integration.py
```

The Day 2 integration output is:

```text
evidence_packet/day2_integrated_evidence_output.json
```

The output includes:

- Integration name
- Integration version
- Source schema
- Source schema version
- Record count
- Search query
- Drug/product matching result
- Validation results
- Duplicate results
- Conflict results
- Human-review results
- Original canonical evidence records

Day 2 execution summary:

| Item | Result |
|---|---:|
| Records processed | 10 |
| Structural validation results | 10 |
| Invalid records | 0 |
| Duplicate relationships | 0 |
| Conflict relationships | 0 |
| Human-review items | 9 |
| Drug A matching result | EXACT_MATCH |

All ten records passed the implemented structural validation checks. This does not establish the authenticity or scientific validity of the underlying sample evidence.

---

## 12. Dependencies

The current capability depends on:

- Python runtime
- Project Python modules
- Project CSV dataset
- Canonical schema
- Normalization module
- Integration adapter
- Validation, matching, duplicate, conflict, and review modules
- Automated pytest suite

The current workflow does not require a live external API connection.

---

## 13. Reproducibility

The workflow is designed to support repeatable processing using the same input dataset and processing configuration.

The project includes earlier integration replay documentation.

However, the Day 2 test count of 39 passing tests should not be interpreted as independent proof of deterministic replay.

The input-file SHA-256 fingerprint supports identification of the processed CSV artifact.

---

## 14. Authority Boundaries

The capability may:

- Ingest supplied evidence
- Normalize records
- Validate data structure
- Identify potential duplicates
- Identify rule-based conflicts
- Perform deterministic drug/product matching
- Generate human-review flags
- Preserve provenance
- Produce structured JSON output

The capability may not:

- Establish medical causality automatically
- Diagnose patients
- Make treatment decisions
- Confirm medicine safety or efficacy
- Approve or reject medicines
- Replace pharmacovigilance professionals
- Make regulatory decisions

---

## 15. Live Integration Status

The current implementation is a local evidence-processing and integration workflow.

Live integration with the wider BHIV Biotech runtime has not been demonstrated by this implementation.

No production deployment or live external-source integration is claimed.

Further integration requires appropriate interface compatibility, source verification, schema approval, and testing.

---

## 16. Integration Verification

The current workflow can be verified by:

1. Checking the supplied CSV dataset.
2. Running the normalization module.
3. Inspecting the normalized JSON output.
4. Running the integration adapter.
5. Checking structural validation results.
6. Checking duplicate and conflict results.
7. Checking drug/product matching results.
8. Checking human-review requirements.
9. Inspecting provenance preservation.
10. Running the automated test suite.

Latest automated test verification:

```text
39 tests collected
39 passed
```

---

## 17. Known Limitations

1. The supplied CSV contains synthetic demonstration data created using ChatGPT. It is not independently authenticated real-world evidence.
2. Structural validation does not scientifically validate evidence.
3. The SHA-256 fingerprint establishes file identity, not source authenticity.
4. Drug matching currently uses exact normalized text matching.
5. Duplicate detection uses deterministic rules and may flag similar content that is not a true duplicate.
6. Conflict detection uses a limited set of explicitly opposing observations.
7. Human-review flags do not establish clinical causality or safety.
8. The current workflow does not establish live external-source integration.
9. The current implementation is not a production pharmacovigilance or laboratory quality-management system.
10. Schema or semantic mapping changes require appropriate review and approval.

---

## 18. Integration Status Summary

| Capability | Current Status |
|---|---|
| CSV ingestion | Implemented |
| Canonical normalization | Implemented |
| Provenance fingerprinting | Implemented |
| Structural validation | Implemented |
| Drug/product matching | Implemented â€” exact normalized matching |
| Duplicate detection | Implemented â€” rule-based |
| Conflict detection | Implemented â€” rule-based |
| Human-review flagging | Implemented |
| Structured JSON output | Implemented |
| Automated testing | 39 tests passed |
| Live BHIV runtime integration | Not established |
| Production deployment | Not established |

**Overall status:** Local Drug Safety Evidence Integration workflow implemented and tested. Further source verification, review, and integration work remains necessary.
---

# 19. FAERS Drug Safety Module â€” Integration Readiness

## 19.1 Component Status

The FAERS module is implemented as an independent component in the existing repository:

`faers/`

It retrieves bounded public adverse-event report data from FDA OpenFDA and performs normalization, report-version handling, descriptive analysis, and human-review flagging.

This component does not modify the existing BHIV_Drug_Safety_Evidence schema or replace the existing synthetic evidence workflow.

## 19.2 Data Source and Retrieval

| Field | Details |
|---|---|
| Source | FDA OpenFDA |
| Dataset | FDA Adverse Event Reporting System (FAERS) |
| Endpoint | https://api.fda.gov/drug/event.json |
| Retrieval method | Public API using Python standard library |
| Retrieval control | Bounded limit and skip parameters |
| Latest verified run | 2026-12-26 |
| API last updated in verified output | 2026-10-28 |

The latest inspected run retrieved three reports. The API total matching-record count is not the number retrieved by this run.

## 19.3 Processing Components

| Component | Responsibility |
|---|---|
| ingestion.py | Bounded OpenFDA retrieval |
| normalization.py | Drug and reaction term normalization |
| version_handling.py | Report-version and potential duplicate-reference handling |
| analysis.py | Separate descriptive drug and reaction frequencies |
| review_flags.py | Human-review queue generation |
| pipeline.py | End-to-end processing |
| tests/test_faers_modules.py | FAERS-specific automated tests |

## 19.4 Structured Output

The pipeline output contains:

- pipeline_status
- source_metadata
- normalized_reports
- version_metadata
- descriptive_analysis
- human_review
- limitations

The descriptive analysis exposes:

- reports_processed
- reports_requiring_human_review
- unique_report_ids
- drug_term_frequency
- reaction_term_frequency

Drug and reaction frequencies are calculated separately. No drug-reaction association is inferred.

## 19.5 Human Review and Version Handling

The inspected three-report run produced:

| Check | Result |
|---|---:|
| Reports checked | 3 |
| Reports requiring review | 3 |
| Missing report-version flags | 1 |
| Potential duplicate-reference flags | 2 |

Duplicate references are retained for human review. They are not treated as confirmed duplicates, and reports are not automatically deleted or merged.

No automated clinical decisions or causality determinations are made.

## 19.6 Reproducibility

From the repository root:

Run the pipeline:

    py -c "from faers.pipeline import run_faers_pipeline; print(run_faers_pipeline(limit=3))"

Run FAERS-specific tests:

    py -m pytest .\faers\tests\test_faers_modules.py -v

Run the complete repository test suite:

    py -m pytest -q --import-mode=importlib

Verified results:

| Verification | Result |
|---|---|
| FAERS-specific tests | 20 passed, 4 subtests passed |
| Original repository test suite | 59 passed, 4 subtests passed |
| Latest clean GitHub snapshot (commit 449072607ccac1bc31c0d27a89fc7bcebeabd43b) | 82 passed, 4 subtests passed; CI successful |
| Clean-clone repository test suite | 71 passed (historical; not rerun against latest corrected state) |
| Clean-clone FAERS pipeline execution | Completed with 3 retrieved reports |

These results describe the recorded verification runs, not a claim that every future environment or API request will produce identical live data.

## 19.7 Dashboard Data Readiness

The module exposes structured aggregates suitable for consumption by a dashboard or another authorized presentation layer.

Available values include:

- Total reports processed.
- Unique report IDs.
- Reports requiring human review.
- Drug-term reporting frequencies.
- Reaction-term reporting frequencies.
- Source and retrieval metadata.
- Review flags and interpretation limitations.

Dashboard implementation belongs to the designated UI/UX workstream.

Dashboard-to-API reconciliation and witnessed UI acceptance have not yet been demonstrated by this producer-side verification.

## 19.8 Scientific and Operational Limitations

1. FAERS reports are spontaneous reports and are not independently validated clinical conclusions.
2. Report counts do not represent incidence.
3. Reporting frequency does not establish risk or causality.
4. Drug and reaction frequencies are calculated separately.
5. Drug-event associations are not inferred.
6. Potential duplicate references require human review.
7. Complete historical report-version tracking is not implemented.
8. Normalized terms are not equivalent to authoritative MedDRA coding.
9. Human review is required for interpretation.
10. The module does not make clinical or regulatory decisions.

## 19.9 Outstanding Integration Dependencies

The following activities remain outside the demonstrated producer-side implementation:

- Confirmation of the receiving service interface and approved data contract.
- Authorization of any shared-runtime adapter or schema changes.
- Dashboard-to-service aggregate reconciliation by the responsible UI/UX workstream.
- BIQOS/Bucket integration through their designated owners and approved interfaces.
- Independent clean-environment and acceptance verification by the designated reviewer.
- Formal Day 4 acceptance and handover evidence.

No production deployment or live BHIV runtime integration is claimed.

## 19.10 FAERS Integration Status Summary

| Capability | Status |
|---|---|
| OpenFDA bounded ingestion | Implemented and executed |
| Drug/reaction normalization | Implemented |
| Report-version handling | Implemented |
| Potential duplicate-reference flags | Implemented |
| Descriptive reporting aggregates | Implemented |
| Human-review queue | Implemented |
| Structured JSON output | Implemented |
| FAERS-specific tests | 20 passed, 4 subtests passed |
| Original repository tests | 59 passed, 4 subtests passed |
| Latest clean GitHub snapshot (commit 449072607ccac1bc31c0d27a89fc7bcebeabd43b) | 82 passed, 4 subtests passed; CI successful |
| Clean-clone tests | 71 passed (historical; not rerun against latest corrected state) |
| Dashboard data availability | Verified in JSON output |
| Dashboard UI reconciliation | Pending |
| Shared BHIV runtime integration | Not established |
| Formal Day 4 acceptance | Pending |

**Overall FAERS status:** Producer-side implementation and initial verification completed. Integration readiness is documented; external interface approvals, dashboard reconciliation, and formal acceptance remain outstanding.
## 19.11 Current Approval and Verification Status — 29 December 2026

The producer-side FAERS implementation and automated testing are complete within the documented scope.

The following dependencies remain open:

- Receiver-side mapping approval by the designated authority.
- Formal schema-owner approval.
- Confirmation of the authoritative receiver-side `INPUT_OUTPUT_CONTRACT.md` wrapper specification.
- Independent FAERS H-01–H-07 verification report.
- H-03/H-04 closure.
- Formal sprint acceptance.
- DEF-005 genuine upstream provenance or an approved alternative closure.
- Wider runtime integration and product acceptance.

The producer schema v1.0.0 approval by Aman does not constitute receiver-side mapping approval.

No receiver-side schema modification or adapter implementation is claimed.

The original EV001–EV010 dataset remains synthetic demonstration data. The separate FAERS OpenFDA workflow does not authenticate those records or resolve DEF-005.

Six supporting screenshots are retained in `evidence_packet/screenshots/`.

**Producer-side implementation:** COMPLETED.

**Local automated testing:** PASS.

**Receiver-side integration approval:** PENDING.

**Independent verification and formal acceptance:** PENDING.



