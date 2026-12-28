# FAERS Reproducibility Record

## 1. Execution Environment
- Operating system: Windows 11
- Python version: 3.14.7
- Python executable: C:\Users\Dell\AppData\Local\Python\pythoncore-3.14-64\python.exe
- Pytest version: 9.1.1
- Repository: BHIV-Engineering-Exchange/bhiv-biotech-Drug_Safety_QC_Evidence_Map
- Branch: day2-final-drug-safety-submission
- Baseline remote commit inspected before current corrections: b61cbaee007e512f08e37ed7c0ed2369399675aa
- Earlier clean-snapshot evidence commit: 2d25138afd4c07e28907934f577f1712997a7f6e

Latest verified PR commit before this documentation update:

ff3e1483e0de43b5d0e50aa11f21bc6e89e450f4

Commit message:

Update FAERS reproducibility record with verified CI and artifact hashes

Repository:
BHIV-Engineering-Exchange/bhiv-biotech-Drug_Safety_QC_Evidence_Map

Branch:
day2-final-drug-safety-submission

Latest verified workflow run: 52278794658, testing commit ff3e1483e0de43b5d0e50aa11f21bc6e89e450f4. An additional successful run on the same commit is 52278787911. This documentation update will be recorded in a subsequent commit on the same branch.

## 2. Latest Test Results

FAERS module command: `py -m pytest .\faers\tests\test_faers_modules.py -q`
- 20 passed
- 4 subtests passed
- No failures

Full repository command: `py -m pytest -q --import-mode=importlib`
- 59 passed
- 4 subtests passed
- No failures

Final execution output: `faers/output/final_test_results.txt`

## 3. Test Count Reconciliation

The latest original repository result after the December 26 corrections is 59 passed, with 4 additional passing subtests.

The historical clean-clone snapshot reported 71 passed. The latest pushed GitHub snapshot was subsequently downloaded and tested in a separate clean folder. It reported 82 passed and 4 subtests passed using `--import-mode=importlib`.

Historical comparison is documented in `faers/TEST_COUNT_RECONCILIATION.md`. Do not present 71 as the current original-repository count.

## 4. OpenFDA Raw Retrieval Evidence

Evidence file: `faers/output/raw_openfda_evidence.json`

Authoritative retrieval timestamp: 2026-12-26T06:56:08.286953+00:00 (UTC).

The main analysis output, final verification output, and raw evidence file were generated from one OpenFDA retrieval. Their retrieval timestamps match exactly.

Raw OpenFDA response SHA-256:

`841858976C11F4A3753A90DF3F7086D83689E5C8A3D8689E9F02591B54E9AF00`

The evidence includes request and retrieval metadata, raw response text, parsed response information, and limitations. The raw response SHA-256 was independently recomputed and matched the stored hash. The same timestamp and three retrieved records were verified across all three output files.

This OpenFDA retrieval evidence is separate from the synthetic EV001-EV010 demonstration dataset.

## 5. Hariom Review Corrections

The following items have been addressed locally:

1. Combined normalization and version review status: `faers/REVIEW_STATUS_CORRECTION.md`
2. Raw OpenFDA response preservation: `faers/output/raw_openfda_evidence.json`
3. Reproducible execution output: `faers/output/final_test_results.txt`
4. Test-count reconciliation: `faers/TEST_COUNT_RECONCILIATION.md`
5. Ingestion error handling: regression tests cover HTTP errors, network timeouts, malformed JSON, invalid response structures, and empty results.
6. Version and duplicate handling: `faers/VERSION_DUPLICATE_HANDLING_EVIDENCE.md`
7. Retrieval timestamp accuracy: `faers/TIMESTAMP_ACCURACY_EVIDENCE.md`
8. Regenerated main and final verification outputs from one retrieval; all three output timestamps and normalized reports match.
9. Added regression coverage confirming duplicate indicator value '1' alone does not trigger review; a duplicate reference independently triggers review.

These corrections have been pushed to the existing branch and submitted for independent review by Hariom. Final independent verification and formal acceptance remain pending.

## 6. SHA-256 Artifact Manifest

| Artifact | SHA-256 |
|---|---|
| faers/output/final_test_results.txt | 8AB13052499F5C8DFB31B18E66FB2D798702029B8DB8DBF6115D8CD8AE3F5356 |
| faers/output/raw_openfda_evidence.json | 841858976C11F4A3753A90DF3F7086D83689E5C8A3D8689E9F02591B54E9AF00 |
| faers/REVIEW_STATUS_CORRECTION.md | 87CB1E61640F3D8FEA402AB8C7092412A84213A8E38A7C466D652EE144E8DC96 |
| faers/TEST_COUNT_RECONCILIATION.md | 84F1A2200BAF216CBB6295E532A1C72358E503A81450D1D15D963CEB95E6B436 |
| faers/VERSION_DUPLICATE_HANDLING_EVIDENCE.md | AB4BB78C5FA5A7FFDFE841D1A06A188D2A0C01974125CA4D6642447BCCC8F066 |
| faers/TIMESTAMP_ACCURACY_EVIDENCE.md | 7842E576D6F428875BBA84DF6F5CD55B58BF6522AE016FF37B8E24ACFBE006D5 |
| faers/tests/test_faers_modules.py | CEE4F3D60A995FEE52BF0EF2DE3EADFD0E16583938356E73AFAE2EC98A2A3FC8 |
| faers/ingestion.py | 3A761D2B0F935118EA575D6C6C0AE03634E8E686E8C428C5C270223420FC080E |
| faers/version_handling.py | 9C6D137C2A29A8938CF7717AC9231FBAB69A884E70CECA7F5F81D06DE10FEC5D |
| faers/pipeline.py | 5269EC063F0BE5D49F636CDA0FA68A2F3507DFEB3047644B2BC018F5B7EA5586 |
| faers/output/faers_analysis_output.json | 4DEA3D64D9234119FC8A477FC8E315E4E5D59C556D47AAE14523E4B04D9F2E5F |
| faers/output/final_verification.json | 4DEA3D64D9234119FC8A477FC8E315E4E5D59C556D47AAE14523E4B04D9F2E5F |

The reproducibility record's own SHA-256 is maintained separately after the document is finalized.

## 7. Scientific and Operational Limitations

- FAERS reports are unvalidated spontaneous reports.
- A report does not establish that a drug caused an event.
- Report counts do not represent incidence or risk.
- Duplicate indicators and references are preserved separately. Unexpected indicators and potential duplicate references are flagged for review; indicator value '1' alone does not trigger review. Records are not automatically deleted or merged.
- Normalized terms are not authoritative MedDRA coding.
- Human review is required for flagged records.
- The pipeline does not make clinical or regulatory decisions.

## 8. Verification Status

Latest clean GitHub snapshot verification:
- Full repository: 82 passed, 4 subtests passed.
- FAERS-specific: 20 passed, 4 subtests passed.
- Execution logs: `faers/output/clean_snapshot_full_test_results.txt` and `faers/output/clean_snapshot_faers_test_results.txt`.
- Clean snapshot evidence commit: 2d25138afd4c07e28907934f577f1712997a7f6e.

Latest GitHub Actions CI verification:
- Workflow: Drug Safety Test Suite.
- Workflow file: `.github/workflows/tests.yml`.
- Workflow run ID: 52278794658.
- Workflow status: completed.
- Workflow conclusion: success.
- Tested commit: ff3e1483e0de43b5d0e50aa11f21bc6e89e450f4.
- Full repository test step: successful.
- FAERS-specific test step: successful.
- Checkout, Python setup, pytest installation, and job completion: successful.
- Workflow run: https://github.com/BHIV-Engineering-Exchange/bhiv-biotech-Drug_Safety_QC_Evidence_Map/actions/runs/52278794658.

Latest PR status, checked at commit ff3e1483:
- PR number: 1.
- State: open.
- Draft: false.
- GitHub mergeable: true.
- GitHub mergeable_state: clean.
- Base branch: main.
- Head branch: day2-final-drug-safety-submission.

Pending:
- Final independent verification and formal acceptance by Hariom.

This record documents local execution, clean-snapshot testing, GitHub Actions CI, and the observed PR status. It does not claim formal acceptance.
