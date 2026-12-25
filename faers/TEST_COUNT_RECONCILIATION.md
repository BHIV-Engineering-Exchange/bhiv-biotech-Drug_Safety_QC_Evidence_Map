# Test Count Reconciliation

## Purpose

This document records test-count changes in the original repository and explains the earlier difference between the original repository and clean-clone test collections.

## Verified Results

| Environment / Stage | Tests passed | Additional subtests |
|---|---:|---:|
| Original repository, historical baseline | 48 | Not separately recorded |
| Original repository, after review-status regression test | 49 | Not separately recorded |
| Original repository, after ingestion error-handling tests | 54 | 4 |
| Original repository, latest run | 58 | 4 |
| Clean clone, separately tested snapshot | 71 | Not separately recorded |

## Historical Test Collection Comparison

The earlier comparison was performed when the original repository had 49 passing tests.

That comparison identified:

- 23 test entries present only in the clean clone.
- 1 test entry present only in the original repository.

The original-only test was:

`faers/tests/test_faers_modules.py::TestFAERSModules::test_pipeline_combines_normalization_and_version_review_status`

The clean-clone-only tests included validation, human review, drug matching, conflict, duplicate, and Day 1 integration tests.

The historical arithmetic was:

49 + 23 - 1 = 71

## Latest Original Repository Results

After the historical comparison, additional regression tests were added for:

- HTTP errors and network timeouts.
- Malformed JSON and invalid API response structures.
- Empty API results.
- Duplicate indicators and duplicate references.
- Retrieval timestamp ordering and UTC handling.

The latest original repository test run reported:

- 58 passed.
- 4 subtests passed.
- No test failures.

The latest FAERS module test run reported:

- 19 passed.
- 4 subtests passed.

## Important Qualification

The earlier collection comparison describes the 49-test stage only.

The original repository now has additional tests. The clean-clone collection has not been rerun against the same latest code snapshot.

Therefore:
- 58 is the latest verified original-repository result.
- 71 is a result from a separately tested clean-clone snapshot.
- The historical arithmetic must not be presented as a current test-count comparison.

## Verification Commands

Original repository full suite:

`py -m pytest -v`

FAERS module suite:

`py -m pytest .\faers\tests\test_faers_modules.py -v`

Historical collection comparison:

`py -m pytest --collect-only -q --import-mode=importlib`

## Acceptance Status

The results are locally reproducible in the original repository.

A fresh clean-clone rerun against the latest code and independent reviewer verification remain pending. Formal acceptance has not been established.
