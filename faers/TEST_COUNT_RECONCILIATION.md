# Test Count Reconciliation

## Purpose

This document records historical and current test-count results for the Drug Safety QC Evidence Map repository, including the FAERS module and the latest clean GitHub snapshot.

## Verified Results

| Environment / Stage | Tests passed | Additional subtests |
|---|---:|---:|
| Original repository, historical baseline | 48 | Not separately recorded |
| Original repository, after review-status regression test | 49 | Not separately recorded |
| Original repository, after ingestion error-handling tests | 54 | 4 |
| Original repository, previous recorded run | 58 | 4 |
| Original repository, latest recorded run | 59 | 4 |
| Original repository, latest FAERS-specific run | 20 | 4 |
| Historical clean-clone snapshot | 71 | Not separately recorded |
| Latest clean GitHub snapshot, full repository | 82 | 4 |
| Latest clean GitHub snapshot, FAERS-specific | 20 | 4 |

## Historical Test Collection Comparison

The earlier comparison was performed when the original repository had 49 passing tests.

That comparison identified:

- 23 test entries present only in the clean clone.
- 1 test entry present only in the original repository.

The original-only test was:

`faers/tests/test_faers_modules.py::TestFAERSModules::test_pipeline_combines_normalization_and_version_review_status`

The historical arithmetic was:

49 + 23 - 1 = 71

This comparison is historical and must not be treated as the current test-count comparison.

## Latest Original Repository Results

The latest recorded original-repository results were:

- Full repository: 59 passed, 4 subtests passed.
- FAERS-specific suite: 20 passed, 4 subtests passed.

## Latest Clean GitHub Snapshot Results

The branch `day2-final-drug-safety-submission` was downloaded from GitHub into a separate clean folder and tested independently.

Full repository command:

`py -m pytest -q --import-mode=importlib`

Result:

- 82 passed.
- 4 subtests passed.
- No test failures.
- Execution time: 0.87 seconds.

FAERS-specific command:

`py -m pytest .\faers\tests\test_faers_modules.py -q`

Result:

- 20 passed.
- 4 subtests passed.
- No test failures.
- Execution time: 0.25 seconds.

Test collection using the same import mode confirmed:

`82 tests collected in 0.31s`

The execution logs are preserved in:

- `faers/output/clean_snapshot_full_test_results.txt`
- `faers/output/clean_snapshot_faers_test_results.txt`

These logs were uploaded in commit:

`2d25138afd4c07e28907934f577f1712997a7f6e`

## Explanation of the Difference

The original repository's latest recorded full-suite result is 59 passed, while the separately downloaded clean GitHub snapshot produced 82 passed.

The clean snapshot contains additional root-level and tests-directory test files. Several test filenames occur in both locations.

Default pytest import mode reports module import conflicts for duplicate basenames. The clean-snapshot test suite therefore uses:

`--import-mode=importlib`

The 82-test result was successfully reproduced using this mode.

The 59 and 82 results refer to different repository snapshots or test collections. They must remain separately identified and must not be represented as identical runs.

## Verification Commands

Original repository full suite:

`py -m pytest -q --import-mode=importlib`

FAERS module suite:

`py -m pytest .\faers\tests\test_faers_modules.py -q`

Clean snapshot full suite:

`py -m pytest -q --import-mode=importlib`

Clean snapshot FAERS suite:

`py -m pytest .\faers\tests\test_faers_modules.py -q`

## CI Status

GitHub Actions CI has been successfully verified.

- Workflow: Drug Safety Test Suite
- Workflow file: `.github/workflows/tests.yml`
- Workflow run ID: `51933076278`
- Workflow run status: completed
- Workflow conclusion: success
- Tested commit: `a0caf94c6cf9d243946f0e339d0f413f2666f894`
- Job: Run Python Tests — completed successfully.

Individual successful steps:
- Checkout repository
- Set up Python
- Install pytest
- Run full repository tests
- Run FAERS-specific tests
- Job completion and cleanup

Both the full repository test suite and FAERS-specific test suite completed successfully in GitHub Actions.

Workflow execution evidence:

https://github.com/BHIV-Engineering-Exchange/bhiv-biotech-Drug_Safety_QC_Evidence_Map/actions/runs/51933076278

The historical local and clean-snapshot test counts above remain separately identified. CI success is additional verification and does not replace those historical results.

## Acceptance Status

- Historical test-count evidence preserved.
- Clean-snapshot test logs preserved.
- GitHub Actions CI successfully verified.
- Independent reviewer verification and formal acceptance remain subject to Hariom's decision.

## Acceptance Status

Producer-side test evidence has been updated and preserved.

Clean-snapshot tests passed, and their execution logs are committed to the existing branch.

Independent reviewer verification and formal acceptance remain subject to Hariom's decision.
