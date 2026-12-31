# BHIV Drug Safety QC Evidence Map
## Independent Technical Verification — H-01 to H-07

**Verification date:** 28 December 2026

## 1. Source repository

- Repository: https://github.com/BHIV-Engineering-Exchange/bhiv-biotech-Drug_Safety_QC_Evidence_Map.git
- Inspected source reference: origin/day2-final-drug-safety-submission
- Inspected commit: a0caf94c6cf9d243946f0e339d0f413f2666f894
- Commit subject: Record successful GitHub Actions CI verification
- Local branch at verification: main

The verification inspected committed artifacts through FETCH_HEAD.
The local modification to REVIEW_PACKET.md was not changed.

## 2. H-01 — Review-status consistency

**Technical status: VERIFIED for the inspected committed outputs.**

Inspected:
- faers/output/faers_analysis_output.json
- faers/output/final_verification.json

Both outputs contained three records:
- 5801206-7
- 10003300
- 10003301

For all three records, review_required was true in:
- normalized_reports
- version_metadata
- human_review.review_queue

The automated comparison returned:
- Normalized count: 3
- Version metadata count: 3
- Review queue count: 3
- Declared reports checked: 3
- Declared reports requiring review: 3
- Status consistency: True for all six output/record comparisons
- Review flag consistency: True for all six output/record comparisons

Observed review flags:
- 5801206-7: MISSING_REPORT_VERSION
- 10003300: POTENTIAL_DUPLICATE_CASE_REFERENCE
- 10003301: POTENTIAL_DUPLICATE_CASE_REFERENCE

Conclusion: H-01 is technically verified against the two inspected committed output files. This does not independently establish historical execution provenance or formal approval.

## 3. H-02 — OpenFDA raw evidence and output linkage

**Technical status: VERIFIED for the inspected preserved artifacts.**

Inspected:
- faers/output/raw_openfda_evidence.json
- faers/output/faers_analysis_output.json

Recorded source:
- FDA OpenFDA
- Endpoint: https://api.fda.gov/drug/event.json
- Request URL: https://api.fda.gov/drug/event.json?limit=3&skip=0
- Query parameters: limit=3, skip=0
- Retrieval timestamp: 2026-12-26T06:56:08.286953+00:00
- API last updated: 2026-10-28
- Total matching records: 21054159
- Records retrieved: 3

Embedded OpenFDA HTTP response body SHA-256 (`raw_response_text`, 197,853 bytes UTF-8):
5610f74b5e5c4135e779957f9b418c5e4bdf9505a732ea8b140ed157b63d9f6b

Full wrapper JSON file SHA-256 (`faers/output/raw_openfda_evidence.json`, 517,975 bytes):
841858976C11F4A3753A90DF3F7086D83689E5C8A3D8689E9F02591B54E9AF00

These two SHA-256 values hash different targets and are both valid. Independent SHA-256 calculation from `raw_response_text` matched the stored `raw_response_sha256` field. (Cross-reference: OI-01 documentation clarification is recorded in local, unpublished commit `8c6a58e29094402bc87651473161868fc6412c5d` in `wt-oi01-docs`; it has not been pushed to the remote PR branch.)

Record-level linkage:
- 5801206-7: matched
- 10003300: matched
- 10003301: matched

All three raw records were found in normalized_reports, and all three normalized reports were found in the raw response.

Raw response text versus embedded JSON:
- Raw text record count: 3
- Embedded JSON record count: 3
- Record IDs matched: True

Conclusion: H-02 is technically verified against the inspected preserved artifacts. This does not independently prove that the historical API request was executed at the recorded time.

## 4. Remaining requirements

The following requirements have not yet been independently verified in this work:

- H-03: Historical reproducibility and execution provenance
- H-04: Original execution records
- H-05: Regression coverage
- H-06: Duplicate and version handling
- H-07: Repository and implementation traceability

These requirements must be assessed separately using original evidence. Missing historical evidence must not be reconstructed or invented.

## 5. Approval boundaries

This report records independent technical verification only.

It does not constitute:
- Hariom's formal technical review approval
- Sarvesh's scientific/domain approval
- Aman's project-owner approval
- Receiving-side integration acceptance

All these approval gates remain separate and pending explicit confirmation.

## 6. Evidence preservation

- Original committed evidence was inspected read-only.
- No original evidence artifacts were modified.
- The existing local modification to REVIEW_PACKET.md was preserved.
- The independent verification report was maintained separately from the source repository during verification. A submission copy will be added to the repository after final review.

---

# Addendum — H-01 to H-07 verification update


The current remote PR source branch HEAD was subsequently verified as:

- Full commit SHA: `4eb0b804f050c09eaf72646ebfb474ddc7c87d11`
- Commit subject: `Finalize FAERS reproducibility and CI verification record`
- Parent commit: `61169c91b1c0cbb7e272e83d301ac1d812f93001`
- Changed file: `faers/REPRODUCIBILITY_RECORD.md`
- Change summary: 37 insertions and 25 deletions.

This subsequent commit changes only the reproducibility documentation file. It was not included in the independent test rerun documented in this report.

The independent test results and conclusions in this report apply to the inspected and tested snapshot `61169c91b1c0cbb7e272e83d301ac1d812f93001`. The commit `4eb0b804f050c09eaf72646ebfb474ddc7c87d11` is recorded separately as the latest PR branch HEAD observed on 29 December 2026.
- Merge base: b92676b43090a402750aae78ae93d1a71495f32e

## 7. Latest repository and PR traceability

### Repository and pull request

- Repository: https://github.com/BHIV-Engineering-Exchange/bhiv-biotech-Drug_Safety_QC_Evidence_Map.git
- Pull request: #1 — Final Day 2 Drug Safety Evidence Integration Submission
- Source branch: `day2-final-drug-safety-submission`
- Target branch: `main`
- Target main commit inspected: `b92676b43090a402750aae78ae93d1a71495f32e`
- Merge base: `b92676b43090a402750aae78ae93d1a71495f32e`

### Independently inspected and tested snapshot

- Commit: `61169c91b1c0cbb7e272e83d301ac1d812f93001`
- Commit subject: `Update test reconciliation with verified GitHub Actions CI`

The independent test results and conclusions in this report apply to this inspected and tested snapshot.

### Latest PR branch HEAD observed on 29 December 2026

- Full commit SHA: `4eb0b804f050c09eaf72646ebfb474ddc7c87d11`
- Commit subject: `Finalize FAERS reproducibility and CI verification record`
- Parent commit: `61169c91b1c0cbb7e272e83d301ac1d812f93001`
- Changed file: `faers/REPRODUCIBILITY_RECORD.md`
- Change summary: 37 insertions and 25 deletions.

This subsequent commit changes only the reproducibility documentation file. It was not included in the independent test rerun documented in this report. It is recorded as the latest PR branch HEAD observed, not as an independently tested commit.

### Branch comparison and implementation traceability

The latest source branch was inspected through the separate local reference:

`refs/verification/day2-final-drug-safety-submission`

This inspection did not require checking out or merging the PR branch.

Historical branch comparison against main at `4eb0b804f050c09eaf72646ebfb474ddc7c87d11` (distinct from the independently tested snapshot `61169c91b1c0cbb7e272e83d301ac1d812f93001`, which was 28 commits ahead of main):

- Commits ahead of main: 29
- Files changed: 91
- Added files: 70
- Modified files: 21
- Deleted files: 0
- Insertions: 23,398
- Deletions: 1,018

The earlier inspected commit `a0caf94c6cf9d243946f0e339d0f413f2666f894` was an earlier branch snapshot with 27 commits ahead of main. It must not be confused with the later inspected and tested snapshot `61169c9`.

The additional commit `61169c9` changed only:

- `faers/TEST_COUNT_RECONCILIATION.md`

Its change summary was 158 insertions and 129 deletions.

Relevant FAERS implementation and test traceability includes:

- `faers/ingestion.py`
- `faers/normalization.py`
- `faers/version_handling.py`
- `faers/review_flags.py`
- `faers/analysis.py`
- `faers/pipeline.py`
- `faers/tests/test_faers_modules.py`

The original FAERS implementation commit was `1c82c26`. Subsequent commits `320bf12` and `723f819` added verification corrections, reproducibility evidence, and regression tests.

**H-07 conclusion: TECHNICALLY VERIFIED.** Repository identity, PR identity, branch relationship, commit references, change totals, and corresponding implementation/test files were traced. This is technical traceability, not formal review approval.

## 8. H-03 — Historical reproducibility and execution provenance

**Technical status: PARTIALLY VERIFIED.**

Inspected preserved records include:
- faers/output/reproducibility_test_log.txt
- faers/output/final_test_results.txt
- faers/README.md
- faers/pipeline.py
- faers/ingestion.py

The reproducibility log records:
- FAERS tests: 19 passed, 4 subtests passed.
- Full repository tests: 58 passed, 4 subtests passed.
- Environment: Python 3.14.7 and pytest 9.1.1.

The final test execution record separately reports:
- FAERS tests: 20 passed, 4 subtests passed.
- Full repository tests: 59 passed, 4 subtests passed.

The README documents pipeline invocation commands and a successful three-record run. Source inspection establishes how the pipeline retrieves, processes, and writes its output and raw evidence.

Limitation: the exact historical pipeline command used to generate the preserved output artifacts, and an explicit historical command-to-output linkage, have not been independently established.

These separate historical test runs must not be combined or represented as one execution.

## 9. H-04 — Original execution records

**Technical status: PARTIALLY VERIFIED — historical execution timestamps and environment details are available for some saved logs, but remain incomplete across all records.**

Preserved execution logs, timestamps, and test records have been located. A separate assessment is still required to determine whether all original execution-record requirements are satisfied.

No missing historical record has been reconstructed or invented.

## 10. H-05 — Regression coverage

**Technical status (historical, author-reported assessment; superseded by Section 18 final status `PARTIALLY VERIFIED`): VERIFIED — independent full-suite reruns passed twice, and targeted FAERS tests passed (20 tests, 4 subtests).**

The committed FAERS test module contains 20 test methods.

Inspected coverage includes:
- Normalization and report metadata.
- Missing report-version review flags.
- Duplicate reference and repeated report-ID handling.
- Descriptive aggregates and review flags.
- Propagation of review status through the pipeline.
- HTTP errors and network timeouts.
- Malformed JSON and invalid response structures.
- Empty API results.
- Duplicate indicator and duplicate reference separation.
- Retrieval timestamp recording.
- Creation and linkage of pipeline output, final verification, and raw evidence artifacts.

The pipeline test uses mocked ingestion. It verifies processing and output behavior but does not independently demonstrate a live OpenFDA API retrieval.

The preserved test results are evidence of recorded historical runs. Independent full-suite and targeted FAERS reruns against `61169c91b1c0cbb7e272e83d301ac1d812f93001` are documented in Sections 17 and 18.

## 11. H-06 — Duplicate and version handling

**Technical status: VERIFIED by source and test inspection.**

Inspected:
- faers/version_handling.py
- faers/tests/test_faers_modules.py

The implementation preserves duplicate indicators separately from duplicate references, flags unexpected indicators and invalid references, and detects repeated report IDs in the retrieved batch.

Inspected tests cover:
- Duplicate indicator and reference separation.
- Indicator-only behavior.
- Unexpected duplicate indicators.
- Invalid duplicate references.

The implementation does not automatically remove or merge records during repeated-ID detection.

This conclusion is limited to the inspected source and tests. It does not constitute formal reviewer approval.

## 12. Updated H-01 to H-07 technical status

| Requirement | Updated technical verification status |
|---|---|
| H-01 | VERIFIED against inspected committed outputs |
| H-02 | VERIFIED against preserved raw evidence and output linkage |
| H-03 | PARTIALLY VERIFIED; matching historical retrieval metadata and independently recalculated raw-response SHA-256 confirmed; exact historical command invocation and explicit output linkage remain unestablished |
| H-04 | PARTIALLY VERIFIED; historical test-log timestamps and environment details are available for some runs, but remain incomplete across all saved logs |
| H-05 | VERIFIED (historical, author-reported assessment; superseded by Section 18 final status `PARTIALLY VERIFIED`); independent full-suite reruns passed twice and targeted FAERS tests passed |
| H-06 | VERIFIED by source and test inspection |
| H-07 | VERIFIED for repository and implementation traceability |

These are technical verification findings, not an overall acceptance decision.

## 13. Approval boundaries remain unchanged

The following approvals remain separate and pending explicit confirmation:
- Hariom's formal technical review approval.
- Sarvesh's scientific/domain approval.
- Aman's project-owner approval.
- Receiving-side integration acceptance.

Technical verification of an H-requirement does not automatically grant any of these approvals.

## 14. Evidence preservation update

- The latest PR branch was fetched into a separate verification reference.
- The local branch was not switched to the PR branch.
- No merge was performed as part of this verification.
- The local modification to REVIEW_PACKET.md was preserved.
- Original committed implementation, test, and output artifacts were inspected read-only.
- The original source report remains in `C:\Users\Microsoft\Downloads\INDEPENDENT_TECHNICAL_VERIFICATION_H01_H07.md` (SHA-256: `C858CD5B6B3A5BCD93E65F7099745BDE1B2216AE6AB5C6DA37B731CF2DC4F8AE`). This file (`reports/INDEPENDENT_TECHNICAL_VERIFICATION_H01_H07.md`) is a separate repository submission candidate.


## 15. H-04 — Additional original execution-record assessment

**Updated technical status: PARTIALLY VERIFIED.**

Additional committed evidence inspected:

- faers/output/clean_snapshot_faers_test_results.txt
- faers/output/clean_snapshot_full_test_results.txt
- faers/TEST_COUNT_RECONCILIATION.md

Recorded clean-snapshot results:

- FAERS-specific suite: 20 passed, 4 subtests passed, 0.25 seconds.
- Full repository suite: 82 passed, 4 subtests passed, 0.87 seconds.
- Full-suite collection: 82 tests collected in 0.31 seconds.

The reconciliation document records the corresponding commands:

- py -m pytest .\faers\tests\test_faers_modules.py -q
- py -m pytest -q --import-mode=importlib

The clean-snapshot evidence commit was inspected:

- Commit: 2d25138afd4c07e28907934f577f1712997a7f6e
- Commit date: 26 December 2026, 14:48:31 (+05:30)
- Subject: Add clean snapshot FAERS and full repository test logs

The reconciliation document also records GitHub Actions evidence:

- Workflow: Drug Safety Test Suite
- Run ID: 51933076278
- Status: completed
- Conclusion: success
- Tested commit: a0caf94c6cf9d243946f0e339d0f413f2666f894

**Remaining limitation:** The clean-snapshot test log files do not independently contain their execution timestamps or Python/pytest environment details. The Git commit timestamp is not proof of the actual test execution time.

Therefore, H-04 remains partially verified. The available original evidence is preserved, but complete execution-record verification has not been established.


## 16. Final consolidated technical verification register

**Status date: 28 December 2026**

| Requirement | Final technical status | Outstanding limitation |
|---|---|---|
| H-01 | VERIFIED | Limited to inspected committed outputs |
| H-02 | VERIFIED | Historical API execution time not independently proven |
| H-03 | PARTIALLY VERIFIED | Historical outputs have matching retrieval timestamps, query parameters and record counts; raw response SHA-256 independently recalculated and matched. Exact historical command invocation and explicit output linkage remain unestablished |
| H-04 | PARTIALLY VERIFIED | Clean-snapshot logs lack independent execution timestamps and environment details |
| H-05 | SOURCE/TEST COVERAGE VERIFIED | Independent test rerun remains pending |
| H-06 | VERIFIED | Based on inspected source and test evidence |
| H-07 | VERIFIED | Repository, PR, branch, commit and implementation traceability established |

This consolidated register supersedes earlier preliminary status entries in this report where they differ.

**Overall technical verification:** Partially complete. Not all seven requirements are fully verified.

**Formal approval status:** Pending. Technical verification does not constitute Hariom's formal technical approval, Sarvesh's scientific/domain approval, Aman's project-owner approval, or receiving-side integration acceptance.


## 17. H-05 Independent Historical Test Rerun

**Verification date:** 28 December 2026

**Target commit:** `61169c91b1c0cbb7e272e83d301ac1d812f93001`

**Independent clone (external environment):** `C:\Users\jadha\BHIV_H05_Independent_Clone`

> **Evidence-transparency note (30 December 2026 audit):** The rerun counts, durations, commands, and environment details recorded in Sections 17 and 18 are author-reported independent reruns performed by Shyamal in the external environment `C:\Users\jadha\BHIV_H05_Independent_Clone`. Raw execution logs for those reruns were not available in this repository or on the current audit host, and that external directory could not be independently inspected on this host. Therefore, these rerun details are reported evidence, not independently reproduced by this audit. Committed clean-snapshot test counts (`faers/output/clean_snapshot_full_test_results.txt` and `faers/output/clean_snapshot_faers_test_results.txt`, documented in Section 15) remain separate repository artifacts.

**Python environment:** Python 3.10.11, dedicated `.venv_h05`

### Environment verification

The following test dependencies were installed and verified inside the dedicated virtual environment:

- pytest 9.2.0
- pytest-asyncio 1.5.0
- hypothesis 6.168.5

### Full test suite

Command:

`python -m pytest -q --import-mode=importlib`

Two independent executions produced:

| Run | Result | Duration |
|---|---|---|
| 1 | 82 passed, 4 subtests passed | 2.07 seconds |
| 2 | 82 passed, 4 subtests passed | 1.27 seconds |

### Targeted FAERS test suite

Command:

`python -m pytest .\faers\tests\test_faers_modules.py -q`

Result:

- 20 passed
- 4 subtests passed
- Duration: 0.97 seconds

This matches the historical FAERS test result recorded in the test reconciliation evidence.

### Warnings and limitations

The test executions emitted a pytest-asyncio deprecation warning because `asyncio_default_fixture_loop_scope` is not explicitly configured. The warning did not cause test failures.

The independent clone's Git status showed local modifications to `REVIEW_PACKET.md` and `TEST_RESULTS.md`. These files were preserved. Their modification mechanism remains unexplained. No claim is made that the checkout was completely clean.

### H-05 conclusion

**TECHNICAL STATUS (author-reported external rerun conclusion; superseded by Section 18 final status `PARTIALLY VERIFIED`): VERIFIED — independent historical test rerun completed.**

The full test suite passed twice, and the targeted FAERS test suite passed once, using the exact historical target commit and a dedicated Python 3.10 environment.

This verifies successful independent test execution. It does not independently establish the historical execution timestamps of previously saved logs or prove the cause of the two documentation modifications.

Formal Hariom technical review, Sarvesh scientific/domain approval, Aman project-owner approval, and receiving-side integration acceptance remain separate pending approval gates.

## 18. Updated Consolidated Technical Verification Register

**Status date: 28 December 2026**

> **Authoritative register:** This updated consolidated register is authoritative and supersedes all earlier H-01 to H-07 status entries in this report, including Section 16.

| Requirement | Updated technical status | Outstanding limitation |
|---|---|---|
| H-01 | VERIFIED | Limited to inspected committed outputs |
| H-02 | VERIFIED | Historical API execution time not independently proven |
| H-03 | PARTIALLY VERIFIED | Historical outputs have matching retrieval timestamps, query parameters and record counts; raw response SHA-256 independently recalculated and matched. Exact historical command invocation and explicit output linkage remain unestablished |
| H-04 | PARTIALLY VERIFIED | Historical execution timestamps and environment details remain incomplete |
| H-05 | PARTIALLY VERIFIED | Committed clean-snapshot test counts (`faers/output/clean_snapshot_*.txt`, Section 15) and 20 FAERS test methods are verified; external rerun counts (`C:\Users\jadha\BHIV_H05_Independent_Clone`, Section 17) are author-reported with raw external rerun logs unavailable for independent inspection on this host; full independent reproduction remains pending |
| H-06 | VERIFIED | Based on inspected source and test evidence |
| H-07 | VERIFIED | Repository, PR, branch, commit and implementation traceability established |

**Overall technical verification:** Partially complete. H-03, H-04, and H-05 remain partially verified.

**Formal approval status:** PENDING.

The following approval gates remain separate and outstanding:

- Hariom — formal technical review
- Sarvesh — scientific/domain approval
- Aman — project-owner approval
- Receiving side — integration acceptance

Successful technical verification does not imply formal approval or overall project acceptance.

## 19. Post-Verification PR Branch Update (29–30 December 2026)

This section records branch movement observed after the historical 28 December 2026 verification. It does not alter the historical tested snapshot `61169c91b1c0cbb7e272e83d301ac1d812f93001` or its recorded test results.

- **Latest published PR #1 HEAD:** `c668006b45b2378e814d0337a4d8ace7110c2c33` (`Update automated test workflow`, `2026-12-29T19:33:43+05:30`)
- **Advancement after historical `4eb0b804` reference:** 10 commits ahead of `4eb0b804f050c09eaf72646ebfb474ddc7c87d11`
- **Latest branch comparison against `main` (`b92676b43090a402750aae78ae93d1a71495f32e`):** 39 commits ahead, 99 files changed, +25,476 / -1,018
- **Test-scope boundary:** Those 10 subsequent commits were **not** part of the independent reruns documented in Section 17.
- **Diff check between `61169c9` and `c668006`:** The inspected core FAERS implementation files (`faers/pipeline.py`, `faers/ingestion.py`, `faers/normalization.py`, `faers/version_handling.py`, `faers/review_flags.py`, `faers/analysis.py`, `faers/tests/`) and primary JSON outputs (`faers/output/raw_openfda_evidence.json`, `faers/output/faers_analysis_output.json`, `faers/output/final_verification.json`) had no differences between `61169c9` and `c668006`. However, `faers/output/clean_snapshot_faers_test_results.txt` (234 → 119 bytes) and `faers/output/clean_snapshot_full_test_results.txt` (396 → 200 bytes) changed at `06b061f` and were not covered by the `61169c9` reruns.
- **OI-01 cross-reference:** `faers/output/raw_openfda_evidence.json` full wrapper SHA-256 (`841858976C11F4A3753A90DF3F7086D83689E5C8A3D8689E9F02591B54E9AF00`, 517,975 bytes) and embedded `raw_response_text` SHA-256 (`5610f74b5e5c4135e779957f9b418c5e4bdf9505a732ea8b140ed157b63d9f6b`, 197,853 bytes UTF-8) hash different targets. Documentation clarification exists only in local, unpublished OI-01 commit `8c6a58e29094402bc87651473161868fc6412c5d` (not yet pushed to PR #1).
- **Status preservation:** `H-03`, `H-04`, and `H-05` remain `PARTIALLY VERIFIED`, and all formal approval gates (`Hariom`, `Sarvesh`, `Aman`, receiving side) remain `PENDING`.
