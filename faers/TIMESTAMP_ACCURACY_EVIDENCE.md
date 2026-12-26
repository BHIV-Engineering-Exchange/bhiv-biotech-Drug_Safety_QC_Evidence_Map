# FAERS Retrieval Timestamp Accuracy Evidence

## Implementation

The retrieval timestamp is recorded after the OpenFDA response body has been read.

The timestamp uses:
`datetime.now(timezone.utc).isoformat()`

The ingestion output preserves:
- Retrieval timestamp
- Exact request URL
- Raw response text
- Source metadata

## Saved evidence verification

Evidence file: `faers/output/raw_openfda_evidence.json`

- Evidence type: RAW_OPENFDA_API_RESPONSE
- Source: FDA OpenFDA
- Records retrieved: 3
- Retrieval timestamp: 2026-12-25T11:29:13.156218+00:00
- Request URL: Present
- Raw response text: Present

## Regression test

Test name:
`test_retrieval_timestamp_is_recorded_after_response_read`

The test verifies:
1. Response body reading occurs before timestamp recording.
2. The timestamp matches the expected ISO-formatted UTC value.
3. The timestamp function receives `timezone.utc`.

## Latest test results

- FAERS module tests: 19 passed, 4 subtests passed.
- Complete repository suite: 58 passed, 4 subtests passed.

## Limitation

This evidence verifies timestamp placement and timezone handling in the implementation. It does not independently certify the accuracy of the FDA server's clock.
