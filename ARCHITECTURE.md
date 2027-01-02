# Drug Safety Evidence Integration — Architecture

## 1. Purpose

The Drug Safety Evidence Integration capability converts structured safety evidence from multiple source representations into a normalized, validated and traceable output.

The capability is designed to support deterministic evidence processing while preserving source provenance, duplicate relationships, conflict information and human-review requirements.

It does not perform clinical diagnosis, automatic causality determination or regulatory decision-making.

---

## 2. High-Level Architecture

The implemented processing flow is:

Multiple Evidence Sources
        |
        v
Multi-Source Integration
        |
        v
Evidence Normalization
        |
        v
Drug/Product Matching
        |
        v
Evidence Validation
        |
        +------------------+
        |                  |
        v                  v
Duplicate Detection   Conflict Detection
        |                  |
        +--------+---------+
                 |
                 v
          Human Review Flag
                 |
                 v
       Structured Evidence Output
                 |
                 v
       Downstream Consumption

---

## 3. Main Implementation Components

### 3.1 Main Tracker

Path:

`drug_safety_tracker.py`

Purpose:

Provides the existing Drug Safety/QC evidence tracking capability and serves as part of the foundation for the integrated evidence workflow.

---

### 3.2 Multi-Source Integration

Path:

`integration/`

Purpose:

Handles integration of structured evidence records from multiple source representations and supports conversion into the canonical evidence-processing workflow.

---

### 3.3 Evidence Normalization

Path:

`normalization/`

Purpose:

Normalizes incoming evidence records into a consistent representation while preserving source-related information.

Normalization does not remove the original source identity.

---

### 3.4 Drug/Product Matching

Path:

`matching/`

Purpose:

Performs deterministic drug/product identity matching.

The matching layer is designed to distinguish exact identity from unmatched or ambiguous cases.

Substring similarity must not be treated as confirmed product identity.

---

### 3.5 Evidence Validation

Path:

`validation/`

Purpose:

Performs deterministic structural validation of evidence records.

Validation includes checks such as required fields, accepted values, identifiers and provenance-related requirements.

Validation is a data-quality operation and does not establish clinical validity or causality.

---

### 3.6 Duplicate Detection

Path:

`duplicates/`

Purpose:

Identifies duplicate or potentially duplicate evidence records.

Detected duplicates are retained and represented as relationships rather than silently deleted.

---

### 3.7 Conflict Detection

Path:

`conflicts/`

Purpose:

Identifies materially conflicting evidence observations or states.

Conflicting records remain preserved so that the original evidence remains traceable.

The conflict detector does not select a scientific winner.

---

### 3.8 Human Review

Path:

`review/`

Purpose:

Identifies conditions requiring human review.

Examples include:

- conflicting evidence;
- ambiguous entity matching;
- incomplete evidence;
- incomplete provenance;
- duplicate records requiring confirmation;
- validation conditions requiring review.

A human-review flag is not a clinical conclusion.

---

### 3.9 Canonical Schema

Path:

`schema/`

Purpose:

Provides the schema-related implementation required to represent evidence consistently across the integration workflow.

The canonical model separates evidence observations, validation state, evidence quality and human-review state.

---

### 3.10 Automated Tests

Path:

`tests/`

Purpose:

Contains automated tests covering validation, matching, duplicate detection, conflict detection, human-review behaviour and integration behaviour.

---

## 4. Data Flow

The expected data flow is:

Source Evidence
    ->
Source / Provenance Capture
    ->
Normalization
    ->
Drug/Product Entity Matching
    ->
Validation
    ->
Duplicate Detection
    ->
Conflict Detection
    ->
Human Review Flag
    ->
Structured Output

Each stage preserves the information required to trace evidence back to its originating source.

---

## 5. Provenance

The system is designed to preserve provenance information associated with evidence records.

Important provenance concepts include:

- source;
- source organisation;
- source identifier;
- evidence identifier;
- transformation/normalization information;
- normalized record;
- validation state.

Provenance preservation is necessary for reproducibility and auditability.

---

## 6. Validation Boundary

Automated validation evaluates structural and data-quality properties.

It does not establish:

- clinical causality;
- medical diagnosis;
- treatment recommendation;
- regulatory approval;
- overall clinical safety.

A validation result must therefore not be interpreted as a clinical conclusion.

---

## 7. Duplicate and Conflict Handling

Duplicate records are not silently deleted.

Conflicting records are not silently merged.

Where a duplicate or conflict is identified, the relevant evidence records remain traceable and the relationship is represented for review.

---

## 8. Human Review Boundary

The system may identify:

`HUMAN_REVIEW_REQUIRED`

It must not convert this state into:

`SAFETY_CONFIRMED`

or:

`CAUSALITY_CONFIRMED`.

Human review remains a separate step from automated validation.

---

## 9. Determinism

The integration capability is intended to provide deterministic processing.

For identical input and identical processing configuration, repeated execution should produce logically equivalent structured output.

A deterministic replay test is included in the project testing workflow.

---

## 10. Testing Architecture

The test structure includes coverage for:

- validation;
- drug/product matching;
- duplicate detection;
- conflict detection;
- human-review logic;
- integration behaviour.

The final test evidence is documented separately in:

`TEST_RESULTS.md`

---

## 11. Authority Boundaries

The capability may:

- ingest evidence;
- normalize evidence;
- validate evidence structure;
- identify duplicates;
- identify conflicts;
- identify ambiguous product matches;
- flag human review;
- preserve provenance;
- produce structured output.

The capability may not:

- establish medical causality automatically;
- make clinical decisions;
- approve or reject medicines;
- replace pharmacovigilance professionals;
- make regulatory decisions.

---

## 12. Known Limitations

The implementation is intended as a deterministic evidence-processing capability.

Automated structural validation does not scientifically validate the underlying evidence.

Conflict detection identifies conflicts according to implemented deterministic rules and does not determine which scientific interpretation is correct.

Human-review flags indicate that additional review is required and do not represent clinical conclusions.

Live integration with the wider BHIV Biotech runtime is separate from isolated capability testing and must not be claimed until independently tested.
---

## 13. Verified Day 2 Implementation Architecture

### 13.1 Actual Input Boundary

The currently verified Day 2 implementation uses:

`sample_data/evidence_records.csv`

This file contains 10 synthetic demonstration records created using ChatGPT. Its source labels represent example source categories and do not establish actual retrieval from those external sources.

Live external-source ingestion is not demonstrated by this implementation.

### 13.2 Verified Processing Flow

The implemented local workflow is:

```text
Synthetic Demonstration CSV
        |
        v
CSV Header and Field Validation
        |
        v
Canonical Evidence Normalization
        |
        v
Provenance Metadata Generation
        |
        v
Structural Evidence Validation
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
Human Review Queue
        |
        v
Integrated JSON Output
```

### 13.3 Implementation Components

The Day 2 implementation includes:

| Component | Implementation |
|---|---|
| Input normalization | `normalization/normalize_evidence.py` |
| Canonical schema | `schema/canonical_schema.json` |
| Integration adapter | `integration/evidence_integration.py` |
| Structural validation | `validation/` |
| Duplicate detection | `duplicates/detect_duplicates.py` |
| Conflict detection | `conflicts/detect_conflicts.py` |
| Drug matching | `matching/drug_matcher.py` |
| Human review | `review/human_review.py` |
| Automated tests | `tests/` |

### 13.4 Latest Verified Execution Results

The latest recorded Day 2 integrated workflow produced:

- Input records: 10
- Structural validation results: 10
- Invalid records: 0
- Duplicate results: 0
- Conflict results: 0
- Human-review items: 9
- Drug A matching status: EXACT_MATCH

All 10 records passing structural validation does not establish authenticity or scientific validity.

The original evidence statuses remain preserved in the normalized records.

### 13.5 Automated Test Verification

Latest recorded full test-suite result:

```text
39 tests collected
39 passed
0 failed
```

The tests cover normalization, structural validation, drug matching, duplicate detection, conflict detection, human-review behaviour and integration.

See `TEST_RESULTS.md` for the detailed test record.

### 13.6 Provenance and Data Integrity

The normalizer records source-related metadata and a SHA-256 fingerprint of the input CSV.

The fingerprint identifies the exact input file contents. It does not authenticate the external origin or scientific accuracy of the records.

Transformation information is preserved through the local workflow.

### 13.7 Implementation Boundaries

The current implementation demonstrates:

- Local CSV-based evidence processing.
- Canonical normalization.
- Structural validation.
- Rule-based duplicate and conflict detection.
- Deterministic drug matching.
- Human-review flag generation.
- Structured JSON output.

It does not demonstrate:

- Live retrieval from all listed public sources.
- Independent authentication of the sample records.
- Clinical causality determination.
- Automated scientific interpretation.
- Production deployment.
- Live integration with the wider BHIV Biotech runtime.

### 13.8 Architecture Status

**Local Day 2 evidence-processing workflow:** Implemented and tested.

**Synthetic demonstration dataset:** Available.

**External-source retrieval:** Not demonstrated.

**Clinical or regulatory decision-making:** Outside implementation scope.

**Latest automated tests:** 39/39 passed.
### 13.9 FAERS/OpenFDA Architecture and Current Status — 29 December 2026

The repository now includes a separate FAERS processing workflow under `faers/`.

The workflow uses bounded retrieval from the FDA OpenFDA drug-event API and processes retrieved reports through the following stages:

1. Bounded OpenFDA API ingestion.
2. Raw response preservation and source metadata recording.
3. Drug and reaction terminology normalization.
4. Report-version handling and potential duplicate identification.
5. Descriptive reporting analysis.
6. Human-review flag generation.
7. Structured JSON output.

#### Implementation Components

| Component | File |
|---|---|
| API ingestion | `faers/ingestion.py` |
| Normalization | `faers/normalization.py` |
| Version handling | `faers/version_handling.py` |
| Descriptive analysis | `faers/analysis.py` |
| Human-review flags | `faers/review_flags.py` |
| Pipeline orchestration | `faers/pipeline.py` |
| Automated tests | `faers/tests/test_faers_modules.py` |

#### Recorded Execution

The latest documented bounded OpenFDA retrieval was performed on 26 December 2026.

- Retrieved reports: 3.
- Query limit: 3.
- Query offset: 0.
- One report had a missing report-version value.
- Two potential duplicate references were identified.
- Human-review requirement: all 3 reports.

These results describe the retrieved sample and processing behaviour. They do not establish incidence, risk, causality or clinical significance.

#### Automated Testing

Latest recorded local results:

- FAERS-specific suite: 20 passed, 4 subtests passed.
- Full repository suite: 59 passed, 4 subtests passed.

These are local test results, not independent verification or formal sprint acceptance.

#### Implementation and Approval Boundaries

The FAERS workflow does not:

- Establish clinical causality.
- Calculate population incidence or actual risk from report counts.
- Automatically delete or merge source reports.
- Make clinical or regulatory decisions.
- Establish production deployment or live BHIV runtime integration.

Receiver-side mapping approval and formal schema-owner approval remain pending. The `REAL_WORLD` compatibility issue remains unresolved. No unauthorized receiver schema modification or integration adapter has been implemented.

The original EV001–EV010 producer dataset remains synthetic demonstration data and is separate from the externally retrieved OpenFDA sample. DEF-005 remains open because genuine upstream provenance for those 10 synthetic records is unavailable.

**Current architecture status:** Original evidence-processing workflow and FAERS implementation are locally implemented and tested. Independent verification, receiver integration approval and formal sprint acceptance remain pending.