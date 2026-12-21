# Day 1 Baseline Audit --- Drug Safety QC Evidence Map

**Audit date:** 21 December 2026\
**Project:** Drug Safety QC Evidence Map\
**Audit scope:** Existing local implementation and evidence
supplied/inspected during Day 1\
**Audit status:** Technical baseline inspection completed; evidence
authenticity remains limited by missing original source documents.

------------------------------------------------------------------------

## 1. Executive summary

The Day 1 inspection reviewed the current file-based ingestion and
normalization workflow, evidence dataset, canonical schema, processing
modules, test suite, existing outputs, and project documentation.

The project currently demonstrates **local CSV-based evidence ingestion
and processing**. No live external API retrieval, production deployment,
or live BHIV production integration was demonstrated.

The independently executed baseline test suite completed successfully:
**23 tests passed, 0 failed**.

The sample dataset contains 10 records (EV001--EV010). One record
(EV005) is explicitly identified as fictional demonstration data. Other
records cannot be authenticated from the CSV alone because their
original supporting source documents were not present in the inspected
evidence packet.

A discrepancy was found between two historical integration output files:
their SHA256 hashes and sizes differ, and the earlier output has an
empty human-review result section while the later output contains nine
source-record review flags. The current normalized input contains nine
`human_review_flag=true` records, and the inspected integration code
explicitly transfers these flags into the output. The historical reason
for the earlier output's missing flags has not been established.
Therefore, deterministic replay is **not independently verified** by
these two files.

No source code or project data was modified during this audit.

## 2. Scope and method

The audit covered:

-   Project directory and root-file inventory.
-   CSV input and current normalization workflow.
-   Evidence source categories and CSV fields.
-   Canonical schema and authority boundaries.
-   Validation, matching, duplicate detection, conflict detection, human
    review, and integration modules.
-   Existing test suite and test documentation.
-   Existing normalized and integrated JSON outputs.
-   Evidence packet, API-sample note, and deployment-proof note.
-   Record-level classification based on available evidence and stated
    limitations.

This is an inspection of the local project as supplied. It is not an
independent scientific, regulatory, or source-authenticity audit.

## 3. Project inventory

The inspected project contains these principal directories:

  -----------------------------------------------------------------------
  Directory                           Observed purpose
  ----------------------------------- -----------------------------------
  `conflicts`                         Conflict detection

  `duplicates`                        Duplicate detection

  `evidence_packet`                   Supporting documentation, code
                                      packet, runtime logs, and review
                                      material

  `integration`                       Integration workflow and generated
                                      output files

  `matching`                          Drug/product matching

  `normalization`                     CSV-to-canonical normalization

  `normalized_data`                   Normalized JSON output

  `review`                            Human-review functions

  `review_packets`                    Review-related material

  `sample_data`                       Sample CSV and matching test data

  `schema`                            Canonical schema

  `screenshots`                       Screenshots

  `tests`                             Automated tests

  `validation`                        Record validation
  -----------------------------------------------------------------------

The project root includes `ARCHITECTURE.md`, `CHANGELOG.md`,
`CURRENT_STATE.md`, `DATA_SOURCE_REGISTRY.md`,
`EVIDENCE_VALIDATION_MODEL.md`, `FINAL_REQUIREMENT_AUDIT.md`,
`HANDOVER.md`, `INTEGRATION.md`, `README.md`, `TEST_RESULTS.md`, and
other supporting documents.

No separately named `ingestion` or `connectors` directory was found in
the inspected top-level directory list.

## 4. Current ingestion workflow

### 4.1 Input artifact

  Property                Observed value
  ----------------------- ---------------------------------------------------
  File                    `sample_data/evidence_records.csv`
  Format                  CSV
  Size                    2,942 bytes
  Last modified           20 August 2026, 7:41:02 PM (local file timestamp)
  Record IDs              EV001--EV010
  Number of records       10
  Number of CSV columns   14

### 4.2 Current processing path

The inspected workflow is:

1.  Existing CSV file is loaded by
    `normalization/normalize_evidence.py`.
2.  CSV fields are mapped to the canonical evidence structure.
3.  Provenance fields are generated by the normalizer.
4.  Normalized records are written to
    `normalized_data/normalized_evidence.json`.
5.  `integration/evidence_integration.py` loads the normalized JSON.
6.  An integration adapter maps canonical field names and enumerations
    to the existing validation/detection module expectations.
7.  Validation, duplicate detection, conflict detection, and drug
    matching are run.
8.  Human-review requirements are assembled.
9.  Structured integration output is saved to
    `integration/integrated_evidence_output.json`.

### 4.3 Ingestion capability assessment

  -----------------------------------------------------------------------
  Capability                          Day 1 finding
  ----------------------------------- -----------------------------------
  Existing CSV file loading           Implemented

  CSV-to-canonical field mapping      Implemented

  Normalized JSON output              Implemented

  Provenance field generation         Implemented, with limitations

  Live FAERS/AEMS retrieval           Not demonstrated

  Live PubMed retrieval               Not demonstrated

  Live DailyMed retrieval             Not demonstrated

  Live ClinicalTrials.gov retrieval   Not demonstrated

  Live API endpoint for this          Not implemented or tested, as
  capability                          stated in API sample documentation

  Production deployment               Not performed or verified, as
                                      stated in deployment proof
                                      documentation
  -----------------------------------------------------------------------

A repository-wide Python search for common HTTP request/API indicators
found matches only in source-name mapping text in the normalizer and its
evidence-packet copy. It did not establish a working API client. The
project's API-samples README explicitly states that no live API endpoint
is implemented or tested.

**Conclusion:** The demonstrated ingestion capability is local,
file-based CSV ingestion. Registry entries for external databases must
not be described as implemented connectors or verified live sources.

## 5. Evidence source and CSV field inventory

### 5.1 Source categories in the 10-record dataset

  Source category             Record count
  ------------------------- --------------
  FAERS/AEMS                             2
  PubMed                                 2
  DailyMed                               1
  ClinicalTrials.gov                     1
  Laboratory QC                          2
  Drug Quality Complaint                 1
  Medication Error Report                1
  **Total**                         **10**

The project data-source registry also documents broader
candidate/reference sources, including OpenFDA, FDA Drug Safety
Communications, WHO pharmacovigilance resources, EMA safety information,
and ICH guidelines. Their presence in a registry does not prove that a
connector is implemented or that retrieval has been tested.

### 5.2 Original CSV fields

The CSV contains these 14 columns:

1.  `Evidence_ID`
2.  `Source`
3.  `Evidence_Type`
4.  `Drug_Product`
5.  `Observation`
6.  `Date`
7.  `Population_Context`
8.  `Measurement_Result`
9.  `Supporting_Documentation`
10. `Evidence_Quality`
11. `Validation_Status`
12. `Limitations`
13. `Reviewer_Action`
14. `Human_Review_Required`

The original CSV does not contain the canonical `source_organisation` or
`evidence_provenance` fields; these are generated/mapped during
normalization.

## 6. Canonical schema summary

Inspected schema:

-   Schema name: `BHIV_Drug_Safety_Evidence`
-   Schema version: `1.0.0`
-   Required fields: 16

Required fields:

1.  `evidence_id`
2.  `source`
3.  `source_organisation`
4.  `evidence_type`
5.  `drug_product_identifier`
6.  `observation`
7.  `date`
8.  `population_context`
9.  `measurement_result`
10. `supporting_documentation`
11. `evidence_provenance`
12. `evidence_quality`
13. `validation_status`
14. `limitations`
15. `reviewer_action`
16. `human_review_flag`

The provenance structure includes `original_source`,
`original_evidence_id`, and `transformation_path`, as well as ingestion
timestamp and source version.

The schema defines authority boundaries that prohibit automatic
causality assessment, clinical decisions, and regulatory approval
decisions, and require human review for uncertainty.

### Schema and implementation observations

-   The normalizer generates provenance, but `source_version` is
    hardcoded to `existing_test1_csv`; this may not uniquely identify
    the actual source artifact/version.
-   The normalizer retains an invalid date string if date parsing fails
    rather than rejecting the record.
-   The normalizer treats only a case-insensitive `"yes"` value as true
    for the source review flag; unexpected values may become false.
-   The validator and canonical schema use different field
    names/enumerations in places. The integration adapter currently maps
    fields and values for compatibility.
-   The validator's provenance check is shallow: it checks for a
    nonempty provenance value rather than validating all required nested
    provenance fields.
-   A structural `VALID` result must not be interpreted as scientific
    verification, source authenticity, safety confirmation, or causality
    confirmation.

## 7. Record-level evidence classification

### 7.1 Classification principles

The classification below is based only on the available CSV content,
inspected project documentation, and files found in the inspected
`evidence_packet` and `sample_data` directories.

A source label or a text description such as "Original safety report" or
"Published scientific article" is not proof that the original document
exists or is authentic.

Categories used:

-   **Explicitly synthetic:** The project itself identifies the record
    as fictional/demo data.
-   **Demo-like / authenticity unverified:** The content or limitations
    indicate demonstration-style, incomplete, or unverified information;
    the original source was not available for authentication.
-   **Source authenticity unverified:** A source document is referenced,
    but the original source artifact was not supplied for verification.

### 7.2 Record classification register

  -----------------------------------------------------------------------------------------------
  Evidence ID    Source               CSV                        Classification   Basis /
                                      supporting-documentation                    limitation
                                      description                                 
  -------------- -------------------- -------------------------- ---------------- ---------------
  EV001          FAERS/AEMS           Original safety report     Source           Original report
                                                                 authenticity     referenced but
                                                                 unverified       not supplied in
                                                                                  inspected
                                                                                  packet

  EV002          FAERS/AEMS           Original safety report     Source           Original report
                                                                 authenticity     referenced but
                                                                 unverified       not supplied in
                                                                                  inspected
                                                                                  packet

  EV003          PubMed               Published scientific       Source           Article
                                      article                    authenticity     referenced but
                                                                 unverified       original
                                                                                  article not
                                                                                  supplied

  EV004          DailyMed             Product labeling document  Source           Label
                                                                 authenticity     referenced but
                                                                 unverified       original
                                                                                  document not
                                                                                  supplied

  EV005          ClinicalTrials.gov   Clinical trial record      **Explicitly     Limitation
                                                                 synthetic**      explicitly
                                                                                  states
                                                                                  "Fictional
                                                                                  demonstration
                                                                                  record"

  EV006          Laboratory QC        Laboratory worksheet       Demo-like /      Worksheet not
                                                                 authenticity     supplied;
                                                                 unverified       applicable
                                                                                  specification
                                                                                  not provided

  EV007          Drug Quality         Quality complaint record   Incomplete /     Supporting
                 Complaint                                       authenticity     documentation
                                                                 unverified       incomplete

  EV008          Medication Error     Medication error report    Authenticity     CSV explicitly
                 Report                                          unverified       says source
                                                                                  information
                                                                                  requires
                                                                                  verification

  EV009          PubMed               Published scientific       Source           Article not
                                      article                    authenticity     supplied;
                                                                 unverified;      findings
                                                                 conflict         conflict with
                                                                 retained         another
                                                                                  evidence record

  EV010          Laboratory QC        Laboratory record          Incomplete /     Raw supporting
                                                                 authenticity     information is
                                                                 unverified       insufficient
  -----------------------------------------------------------------------------------------------

### 7.3 Classification summary

-   Explicitly synthetic: **1** (EV005).
-   Source authenticity unverified with a source document referenced:
    **5** (EV001--EV004 and EV009).
-   Demo-like, incomplete, or otherwise unverified: **4** (EV006--EV008
    and EV010).
-   Independently authenticated real records from the inspected
    materials: **0 confirmed**.

This does **not** establish that the unverified records are false. It
means the inspected materials are insufficient to authenticate them.
Original source documents, source URLs/identifiers, and retrieval
evidence would be needed for that verification.

## 8. Baseline automated tests

The baseline test command was independently executed in the local
project:

``` powershell
py -m pytest tests -v
```

Observed result:

-   Python: 3.14.7
-   pytest: 9.1.1
-   Tests collected: 23
-   Passed: **23**
-   Failed: **0**
-   Reported execution time: 0.15 seconds

The inspected test coverage included conflict detection,
exact/partial/unmatched matching, case/whitespace normalization,
duplicate source IDs, human review, integration, validation, missing
fields, invalid types/status, missing provenance, empty datasets,
conflicting records, and ambiguous product matching.

This is the independently observed local baseline execution. It should
be distinguished from historical test summaries in project
documentation.

## 9. Existing integration output comparison

Two existing files were compared:

-   `integration/output_run_1.json`
-   `integration/integrated_evidence_output.json`

### 9.1 Observed file metadata

  -------------------------------------------------------------------------------------------------------------------------------------------------------------
  Property                                                             `output_run_1.json`                                    `integrated_evidence_output.json`
  ------------------- -------------------------------------------------------------------- --------------------------------------------------------------------
  Size                                                                        16,026 bytes                                                         18,915 bytes

  Last modified                                              30 September 2026, 8:34:14 AM                                        30 September 2026, 6:53:08 PM

  SHA256                `93E6CFF9CE61DC977ECC4A29E13CE5419E200628C936E81BDA8C003DD65CE304`   `C15DEA95E9050A10C60E3A9DB315BF2A60AB1D93D4C5040769152BB953A5BFC8`
  -------------------------------------------------------------------------------------------------------------------------------------------------------------

The hashes differ.

### 9.2 Compared output sections

  -----------------------------------------------------------------------
  Component                           Comparison result
  ----------------------------------- -----------------------------------
  Integration name/version            Same

  Source schema/version               Same

  Record count                        Same: 10

  Query                               Same: Drug A

  Validation results                  Same: 10 VALID

  Duplicate results                   Both empty

  Conflict results                    Both empty

  Drug matching                       Same: EXACT_MATCH for normalized
                                      product `drug a`

  Original `records` section          No differences reported by the
                                      PowerShell comparison

  Human-review results                Different
  -----------------------------------------------------------------------

The earlier output has an empty `human_review_results` section. The
later output contains **9** entries with reason
`SOURCE_RECORD_REVIEW_FLAG`.

The current normalized input was inspected and contains:

-   `human_review_flag=true`: 9 records
-   `human_review_flag=false`: 1 record

The current `integration/evidence_integration.py` explicitly loops
through canonical source records and appends a
`SOURCE_RECORD_REVIEW_FLAG` item whenever `human_review_flag is True`.
This explains the nine entries in the later output.

Both output files report the same integration version (`1.0.0`), schema
version (`1.0.0`), record count (`10`), and query (`Drug A`). However,
the earlier output's historical execution conditions and the reason its
human-review section is empty have not been established.

**Conclusion:** The two existing files do not independently demonstrate
deterministic replay. This is a historical output discrepancy. It is not
sufficient evidence by itself to conclude that the current code is
nondeterministic. A controlled rerun using the same input, code,
environment, and defined handling of volatile fields would be needed to
test reproducibility.

## 10. Module-level baseline observations and limitations

  ---------------------------------------------------------------------------------------
  Module                                  Observed role           Day 1 observations /
                                                                  limitations
  --------------------------------------- ----------------------- -----------------------
  `normalization/normalize_evidence.py`   CSV-to-canonical        Provenance generated;
                                          normalization           hardcoded source
                                                                  version; invalid dates
                                                                  retained as strings;
                                                                  unexpected review-flag
                                                                  values may become false

  `validation/validate_evidence.py`       Structural record       Field and enumeration
                                          validation              mapping differs from
                                                                  canonical schema;
                                                                  provenance validation
                                                                  is shallow

  `matching/drug_matcher.py`              Product-name matching   Exact normalized text
                                                                  match does not
                                                                  establish real product
                                                                  identity; ambiguous
                                                                  branch appears
                                                                  practically unreachable
                                                                  because normalized
                                                                  names are deduplicated
                                                                  into a set

  `duplicates/detect_duplicates.py`       Duplicate relationship  Uses adapter field
                                          detection               names; duplicate
                                                                  findings are not
                                                                  converted into a
                                                                  dedicated human-review
                                                                  queue by current
                                                                  integration

  `conflicts/detect_conflicts.py`         Phrase-based conflict   Limited phrase
                                          detection               vocabulary; no
                                                                  resolution/winner
                                                                  selection,
                                                                  appropriately

  `review/human_review.py`                Review-flag creation    Validation review
                                                                  focuses on INVALID;
                                                                  duplicate review is not
                                                                  wired into integration;
                                                                  review reasons are not
                                                                  consolidated into one
                                                                  comprehensive queue

  `integration/evidence_integration.py`   Orchestrates processing Preserves original
                                          and creates output      records; adapter maps
                                                                  fields/enums;
                                                                  source-level review
                                                                  flags are appended;
                                                                  does not establish
                                                                  scientific or
                                                                  regulatory conclusions

  `drug_safety_tracker.py`                Local CSV               Basic tracker; not a
                                          search/filter/display   full canonical evidence
                                                                  or provenance interface
  ---------------------------------------------------------------------------------------

These are inspection observations, not changes made during Day 1.

## 11. Safety, authority, and deployment boundaries

The project documentation and inspected schema state that the capability
does not make clinical, causality, or regulatory decisions.

The local deployment-proof README states that execution occurred in a
local Windows development environment and that no production or external
deployment was performed or verified.

Accordingly, this audit does not claim:

-   Clinical safety or efficacy confirmation.
-   Causality determination.
-   Treatment or diagnostic recommendations.
-   Regulatory approval or compliance certification.
-   Live API integration.
-   Production deployment.
-   Live BHIV production integration.

Human review remains necessary for uncertainty, incomplete evidence,
conflicts, and source-level review flags.

## 12. Day 1 completion matrix

  ----------------------------------------------------------------------------------
  Assigned Day 1          Status                  Evidence / outcome
  requirement                                     
  ----------------------- ----------------------- ----------------------------------
  Baseline current        **Completed for local   CSV input, normalizer, integration
  ingestion               workflow inspection**   path inspected; live external
                                                  retrieval not demonstrated

  Evidence sources and    **Completed**           Seven source categories and 14 CSV
  fields                                          fields inventoried

  Schemas                 **Completed**           Canonical schema v1.0.0 and
                                                  required fields/authority
                                                  boundaries inspected

  Baseline tests          **Completed**           Independently executed 23 passed,
                                                  0 failed

  Classify real           **Completed with        EV005 explicitly synthetic;
  vs. synthetic evidence  explicit authenticity   remaining records classified as
                          limitations**           unverified/incomplete/demo-like;
                                                  no records independently
                                                  authenticated

  Current workflow and    **Completed**           Main processing modules inspected
  limitations                                     

  Existing output/replay  **Completed;            Historical output files differ;
  check                   discrepancy recorded**  deterministic replay not
                                                  independently verified

  Day 1 documentation     **This report           Consolidated baseline audit
                          prepared**              
  ----------------------------------------------------------------------------------

### Overall Day 1 assessment

The assigned Day 1 **inspection and baseline assessment activities are
complete** based on the available local project and evidence. The
limitations and unresolved verification items are explicitly recorded
rather than being represented as completed capabilities.

This completion does not mean that live ingestion, source
authentication, production deployment, or deterministic replay has been
achieved. Those remain limitations or follow-up items for subsequent
work.

## 13. Recommended follow-up items for Day 2

1.  Obtain original source artifacts or verifiable source
    identifiers/URLs for records requiring authentication.
2.  Define a source-version and provenance strategy tied to the actual
    input artifact and retrieval method.
3.  Review schema/validator field and enumeration alignment with the
    responsible schema authority.
4.  Review handling of invalid dates and unexpected human-review flag
    values.
5.  Ensure duplicate and other uncertainty conditions are represented
    appropriately in human review.
6.  If reproducibility is required, conduct a controlled rerun with
    identical inputs and code, and explicitly define how timestamps or
    other volatile fields are treated.
7.  Preserve EV009's conflicting status and all unresolved evidence; do
    not automatically resolve or discard records.

------------------------------------------------------------------------

**Audit boundary:** This report records the observed local project state
and execution evidence available during the Day 1 inspection. It does
not certify source authenticity, scientific validity, clinical safety,
causality, regulatory status, or production readiness.
