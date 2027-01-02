# FAERS 2025 Pilot — Pre-Retrieval Technical Audit Report

**Audit date:** 2 January 2027  
**Project:** FAERS 2025 Drug Safety Pilot  
**Research domain:** Pharmacovigilance / Drug Safety  
**Audit status:** PRE-RETRIEVAL TECHNICAL AUDIT COMPLETED  
**Bulk retrieval status:** NOT STARTED

---

## 1. Audit Objective

The objective was to review the technical readiness, retrieval safeguards, evidence integrity and quality-control mechanisms of the FAERS 2025 pilot before full data collection.

The audit covered the approved configuration, pagination, retry handling, partial retrieval protection, duplicate/version handling, quality checks, controlled-test evidence and automated tests.

No bulk retrieval was initiated during this audit.

## 2. Approved Research Scope

**Data source:** FDA OpenFDA Drug Event API  
**Endpoint:** https://api.fda.gov/drug/event.json

**Reporting date field:** `receivedate`

**Approved period:** 1 January 2025 – 31 December 2025

**Approved medicines and observed matching totals:**

| Medicine | Matching reports |
|---|---:|
| Atorvastatin | 11,028 |
| Metformin | 25,635 |
| Ibuprofen | 15,798 |
| Total | 52,461 |

These are observed API matching totals. They must not be interpreted as unique patients, incidence estimates or confirmed adverse reactions attributable to the medicines. Results from separate medicine queries may overlap.

## 3. Retrieval Configuration Review

The approved configuration was reviewed.

| Parameter | Configured value |
|---|---:|
| Page size | 500 |
| Maximum API limit | 1,000 |
| Maximum skip | 25,000 |
| Request timeout | 60 seconds |
| Maximum retries | 3 |
| Base backoff interval | 2 seconds |

The pagination plan was checked:

| Medicine | Planned pages | Final page skip | Final page limit |
|---|---:|---:|---:|
| Atorvastatin | 23 | 11,000 | 28 |
| Metformin | 51 | 25,000 | 635 |
| Ibuprofen | 32 | 15,500 | 298 |
| Total | 106 | — | — |

The implementation includes a safeguard that raises an error when the remaining records exceed the supported API limit at the maximum skip position.

Dedicated boundary tests were added and passed.

## 4. Retrieval Safeguards Reviewed

The following behaviours were reviewed:

- Exponential backoff for retryable request failures.
- No retry for specified permanent client-side HTTP errors.
- Validation of API response structure and record counts.
- Detection of changes in API totals and update metadata.
- Detection of incomplete page retrieval.
- Prevention of overwriting existing evidence.
- Preservation of successfully retrieved pages if a later request fails.
- Prevention of a misleading complete summary or quality audit after a failed multi-page retrieval.

Automatic resumption of interrupted retrievals is not implemented. Recovery must use a separately reviewed procedure that preserves query, pagination and evidence consistency.

## 5. Duplicate and Version Handling

OpenFDA version-handling tests passed.

The reviewed implementation preserves report identifiers, version information and duplicate-reference metadata.

The system does not automatically delete or merge reports.

Potential duplicate references are flagged for human review. A duplicate indicator alone is not treated as sufficient evidence to remove a report.

## 6. Quality-Control Review

The quality-check implementation and its tests were reviewed.

The audit covers:

- Missing report identifiers and version information.
- Repeated report identifiers.
- Duplicate-reference metadata.
- Inconsistent API totals.
- Inconsistent API update dates.
- Page record-count mismatches.
- Expected versus retrieved record counts.
- Human-review requirements.

The quality audit does not make clinical decisions or confirm causality.

## 7. Controlled Atorvastatin Test Evidence

**Evidence folder:** `controlled_test_20261231/`

The controlled test retrieved five Atorvastatin reports from the observed matching total of 11,028.

**Retrieval status:** INCOMPLETE — CONTROLLED TEST ONLY

The evidence package contains:

1. Raw API response.
2. Retrieval summary.
3. Original quality audit.
4. Corrected quality audit.
5. SHA-256 manifest.

All four evidence-file hashes were independently recalculated and matched the corresponding manifest entries.

The raw response SHA-256 was also independently verified.

### Quality findings

One report, identifier `10144708`, was flagged for a potential duplicate case reference.

The report contains duplicate-reference metadata associated with two sources.

This finding requires human review. It is not a confirmed duplicate and does not justify automatic deletion or merging.

The corrected quality audit also identifies the mismatch between five retrieved records and the expected 11,028 matching records.

The controlled test must not be presented as a complete dataset.

## 8. Automated Test Results

The combined FAERS and pilot test suites were executed after the addition of two pagination boundary tests.

Command:

`py -m pytest .\faers\tests .\faers\pilot_2025\tests -q`

**Recorded result:**

- 55 passed
- 4 subtests passed
- 0 failures
- Execution time: 0.93 seconds

Additional targeted results:

| Test area | Result |
|---|---|
| Pagination boundary tests | 2 passed |
| OpenFDA version handling | 3 passed |
| Quality checks | 11 passed |

These results establish that the tested behaviours passed in the local environment. They do not establish external platform acceptance or formal scientific validation.

## 9. Documentation and Repository Preparation

The following documentation and repository preparation activities were completed:

- Pilot README created.
- Pre-retrieval audit report prepared.
- Temporary development scripts excluded through pilot-specific `.gitignore` rules.
- Historical backups retained locally.
- Python cache and test-cache exclusions retained.
- Controlled-test evidence package retained.
- GitHub remote branch checked; the pilot directory was not present on the inspected branch at the time of review.

The pilot files have not yet been uploaded.

## 10. Outstanding Limitations and Approvals

The following items remain outstanding:

1. Full retrieval for all three approved medicines has not started.
2. Interrupted retrieval recovery requires a separately reviewed procedure.
3. Potential duplicate-reference findings require human review.
4. Runtime API totals and update metadata must be checked again during actual retrieval.
5. Required project approval must be confirmed before bulk retrieval.
6. Independent technical review and formal pilot acceptance remain separate from local test success.

## 11. Scientific and Regulatory Interpretation

FAERS is a spontaneous adverse-event reporting system.

Reports do not independently establish causality, incidence or absolute risk. Multiple medicines and reactions may be recorded in one report.

The pilot is intended to support traceable evidence retrieval and descriptive safety-reporting analysis. Findings must be interpreted cautiously and must not be presented as proof that a medicine caused an adverse event.

The dataset is based on US reporting and should not be assumed to represent Indian patient populations.

Human review remains necessary for ambiguous or flagged evidence.

## 12. Final Audit Conclusion

**PRE-RETRIEVAL TECHNICAL AUDIT COMPLETED.**

The reviewed configuration, pagination logic, retry safeguards, partial-retrieval protections, duplicate/version handling, quality checks and controlled-test evidence passed the documented local verification activities.

The combined automated test suite recorded 55 passed tests and 4 passed subtests.

The pilot is technically prepared for the next approval and review stage.

**This conclusion does not constitute formal project acceptance, scientific validation or authorization to begin bulk retrieval.**

**Bulk retrieval remains NOT STARTED.**

---

**Prepared by:** Drug Safety / Pharmacovigilance Research Domain  
**Audit date:** 2 January 2027