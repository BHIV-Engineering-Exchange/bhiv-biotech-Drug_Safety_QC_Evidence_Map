# FAERS Version and Duplicate Handling Evidence

## Purpose
Document how the FAERS module preserves report-version and duplicate-related metadata for human review.

## Implemented behavior

1. Missing report versions:
   - Missing `safetyreportversion` is flagged as `MISSING_REPORT_VERSION`.
   - The original report is retained.

2. Repeated report IDs:
   - Repeated `safetyreportid` values within the retrieved batch are flagged as `REPEATED_REPORT_ID_IN_RETRIEVED_BATCH`.
   - Records are not deleted or merged.

3. Explicit duplicate indicators:
   - The original `duplicate` field is preserved as `duplicate_indicator`.
   - Unexpected values are flagged as `UNEXPECTED_DUPLICATE_INDICATOR`.

4. Duplicate references:
   - The `reportduplicate` object is preserved separately as `duplicate_reference`.
   - Its `duplicatesource` and `duplicatenumb` values are extracted.
   - A reference is flagged as `POTENTIAL_DUPLICATE_CASE_REFERENCE`.
   - Invalid reference structures are flagged as `INVALID_DUPLICATE_REFERENCE`.

## Regression test coverage

The FAERS test suite covers:
- Missing report-version flags.
- Repeated report IDs within a batch.
- Duplicate indicator and duplicate-reference handling separately.
- Unexpected duplicate indicator values.
- Invalid duplicate-reference structures.
- Preservation of records without automatic deletion or merging.

## Latest test results

- FAERS module tests: 18 passed, 4 subtests passed.
- Complete repository suite: 57 passed, 4 subtests passed.

## Interpretation boundaries

These checks identify metadata requiring review. They do not establish that two reports are clinically identical, confirm a duplicate case, determine causality, or authorize automatic deletion or merging.

Human review remains required.
