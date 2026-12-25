# FAERS Reproducibility Record

## 1. Execution Environment
- Operating system: Windows 11
- Python version: 3.14.7
- Python executable: C:\Users\Dell\AppData\Local\Python\pythoncore-3.14-64\python.exe
- Pytest version: 9.1.1
- Repository: BHIV-Engineering-Exchange/bhiv-biotech-Drug_Safety_QC_Evidence_Map
- Branch: day2-final-drug-safety-submission
- Baseline remote commit inspected before current corrections: b61cbaee007e512f08e37ed7c0ed2369399675aa
- Final delivery commit: Pending upload and verification.

## 2. Latest Test Results

FAERS module command: py -m pytest .\faers\tests\test_faers_modules.py -v
- 19 passed
- 4 subtests passed
- No failures

Full repository command: py -m pytest -v
- 58 passed
- 4 subtests passed
- No failures

Full execution output: faers/output/reproducibility_test_log.txt

## 3. Test Count Reconciliation

The latest original repository result is 58 passed, with 4 additional passing subtests.

The separately tested clean-clone snapshot previously reported 71 passed. It has not been rerun against the latest corrected repository state.

Historical comparison is documented in faers/TEST_COUNT_RECONCILIATION.md. Do not present 71 as the current original-repository count.

## 4. OpenFDA Raw Retrieval Evidence

Evidence file: faers/output/raw_openfda_evidence.json

Retrieval timestamp: 2026-12-25T11:29:13.156218+00:00

Raw OpenFDA response SHA-256:
5610f74b5e5c4135e779957f9b418c5e4bdf9505a732ea8b140ed157b63d9f6b

The evidence includes request and retrieval metadata, raw response text, parsed response information, and limitations.

This OpenFDA retrieval evidence is separate from the synthetic EV001-EV010 demonstration dataset.

## 5. Hariom Review Corrections

The following items have been addressed locally:

1. Combined normalization and version review status: faers/REVIEW_STATUS_CORRECTION.md
2. Raw OpenFDA response preservation: faers/output/raw_openfda_evidence.json
3. Reproducible execution output: faers/output/reproducibility_test_log.txt
4. Test-count reconciliation: faers/TEST_COUNT_RECONCILIATION.md
5. Ingestion error handling: regression tests cover HTTP errors, network timeouts, malformed JSON, invalid response structures, and empty results.
6. Version and duplicate handling: faers/VERSION_DUPLICATE_HANDLING_EVIDENCE.md
7. Retrieval timestamp accuracy: faers/TIMESTAMP_ACCURACY_EVIDENCE.md

These corrections provide local evidence. Independent verification and formal acceptance remain pending.

## 6. SHA-256 Artifact Manifest

| Artifact | SHA-256 |
|---|---|
| faers/output/reproducibility_test_log.txt | 84845B6A34CA2B5BDC7AC80455BC2C77F6F11C8F4A4FE8E4C3F2F88DFEECD145 |
| faers/output/raw_openfda_evidence.json | 9F147703FFDDBC6CB63AF14C8977A79E8AF0D651B8555BF3A6CA1242E92052F4 |
| faers/REVIEW_STATUS_CORRECTION.md | 87CB1E61640F3D8FEA402AB8C7092412A84213A8E38A7C466D652EE144E8DC96 |
| faers/TEST_COUNT_RECONCILIATION.md | 32711D44053052A71A05A124EE5F647425587C0977DA0B749E34738EAB37880E |
| faers/VERSION_DUPLICATE_HANDLING_EVIDENCE.md | AB4BB78C5FA5A7FFDFE841D1A06A188D2A0C01974125CA4D6642447BCCC8F066 |
| faers/TIMESTAMP_ACCURACY_EVIDENCE.md | 7842E576D6F428875BBA84DF6F5CD55B58BF6522AE016FF37B8E24ACFBE006D5 |
| faers/tests/test_faers_modules.py | ADA0D1106398AAF931DF59E035D529CE2300FB2B9B5780FDD94C2DE226C05D85 |
| faers/ingestion.py | 3A761D2B0F935118EA575D6C6C0AE03634E8E686E8C428C5C270223420FC080E |
| faers/version_handling.py | 9C6D137C2A29A8938CF7717AC9231FBAB69A884E70CECA7F5F81D06DE10FEC5D |
| faers/pipeline.py | 8D956EC69C54DE2AB2B63310C73C30282533A0B90C5595AD0C8549C27BB94C12 |

## 7. Scientific and Operational Limitations

- FAERS reports are unvalidated spontaneous reports.
- A report does not establish that a drug caused an event.
- Report counts do not represent incidence or risk.
- Duplicate indicators and references are preserved and flagged; records are not automatically deleted or merged.
- Normalized terms are not authoritative MedDRA coding.
- Human review is required for flagged records.
- The pipeline does not make clinical or regulatory decisions.

## 8. Verification Status

Local implementation and regression testing are complete for the corrections listed above.

Pending:
- Upload and verification of the latest local changes on the existing GitHub branch.
- Independent review by Hariom.
- Formal acceptance by the responsible project reviewers.

This record documents local execution and evidence. It does not claim independent verification or formal acceptance.
