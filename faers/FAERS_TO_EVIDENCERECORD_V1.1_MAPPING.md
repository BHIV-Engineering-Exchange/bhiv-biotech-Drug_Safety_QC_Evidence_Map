# FAERS to EvidenceRecord v1.1 — Proposed Mapping

## 1. Purpose

This document proposes a field-level mapping between the producer-side FAERS output and the receiver-side `EvidenceRecord` schema version 1.1.

It incorporates the technical feedback provided by Gauri following inspection against AYUSHMAN's EvidenceRecord v1.1 validation.

The purpose is to document the agreed technical mapping rules, identify compatibility limitations, and obtain formal schema-owner approval before adapter implementation.

## 2. Approval Status

**Status: TECHNICAL REVIEW COMPLETED — FORMAL SCHEMA-OWNER APPROVAL PENDING**

- Producer-side FAERS implementation: completed.
- Producer-side contract `BHIV_Drug_Safety_Evidence v1.0.0`: approved by Aman.
- Receiver-side `EvidenceRecord` schema: version 1.1 inspected.
- Technical mapping review by Gauri: completed; mapping considered acceptable subject to the documented rules and limitations.
- Formal schema-owner approval: pending.
- Adapter implementation: not started.
- Receiver schema modification: not authorized.

Aman's approval of the producer-side contract does not constitute approval of the receiver-side mapping.

## 3. Source and Target

**Source:** FDA OpenFDA FAERS pipeline output.

Primary output:

`faers/output/faers_analysis_output.json`

The output contains:

- `pipeline_status`
- `source_metadata`
- `normalized_reports`
- `version_metadata`
- `descriptive_analysis`
- `human_review`
- `limitations`

**Target:** Receiver-side `EvidenceRecord` schema version `1.1`.

## 4. Proposed Field Mapping

| EvidenceRecord v1.1 field | Proposed FAERS source | Mapping status | Notes |
|---|---|---|---|
| `evidence_id` | Generated for each drug–reaction pair | Proposed | Use the receiver's approved ID-generation mechanism after formal approval. |
| `drug_name` | `normalized_reports[].drugs[].normalized_term` | Proposed | One output record per drug–reaction pair. |
| `drug_identifier` | No confirmed equivalent | Optional / null | Do not derive or invent an identifier. |
| `adverse_event` | `normalized_reports[].reactions[].normalized_term` | Proposed | One output record per drug–reaction pair. |
| `source` | `source_metadata.source` | Proposed | Expected source label: FDA OpenFDA. |
| `data_origin` | FAERS source context | Required; compatibility blocker | Expected value: `REAL_WORLD`. AYUSHMAN currently rejects this value. |
| `source_record_id` | Composite identifier | Proposed | Format: `<report_id>:<drug>:<reaction>`. |
| `evidence_type` | FAERS spontaneous adverse-event reporting context | Pending sign-off | Free-text field. Proposed value requires responsible-owner sign-off. |
| `event_date` | No confirmed equivalent in inspected output | Optional / null | Do not substitute retrieval date for event date. |
| `retrieved_at` | `source_metadata.retrieval_timestamp` | Proposed | Represents retrieval time, not event time. |
| `source_url` | `source_metadata.source_endpoint` | Proposed, subject to validation | Must be a valid HTTP(S) URL. Confirmed endpoint must accurately represent the source. |
| `schema_version` | Receiver schema version | Proposed | Must be `1.1`. |
| `provenance.source_system` | `source_metadata.source` | Proposed | Candidate value: FDA OpenFDA. |
| `provenance.underlying_dataset` | FAERS source context | Proposed | Candidate value: FDA FAERS. |
| `provenance.retrieval_method` | Actual pipeline retrieval process | Proposed | Describe the actual OpenFDA API retrieval method. |
| `provenance.transformation` | Actual FAERS normalization process | Proposed | Describe the transformations actually performed. |
| `provenance.source_record_id` | Original `normalized_reports[].report_id` | Proposed | Preserve the original report identifier here, without the drug–reaction suffix. |
| `raw_record_reference` | Preserved raw OpenFDA report reference | Proposed | Free-text field. Use an accurate reference to the preserved raw report. |
| `entity_resolution_status` | Receiver default | Proposed | Use `UNRESOLVED` initially unless an approved resolution process establishes otherwise. |
| `canonical_entity_name` | No confirmed mapping | Unresolved | Do not populate without an approved resolution process. |
| `canonical_entity_identifier` | No confirmed mapping | Unresolved | Do not invent identifiers. |
| `association_type` | Receiver enum `REPORTED_ASSOCIATION` | Proposed | Represents a reported association, not proven causality. |

## 5. Provenance Proposal

The following provenance values are proposed for receiver review:

- `source_system`: FDA OpenFDA
- `underlying_dataset`: FDA FAERS
- `retrieval_method`: OpenFDA API retrieval
- `transformation`: FAERS normalization and descriptive processing
- `source_record_id`: Original FAERS report identifier.

The original report identifier must remain available in `provenance.source_record_id`, even when the top-level `source_record_id` uses the composite drug–reaction identifier.

All provenance values must accurately describe the actual retrieval and transformation process.

## 6. Important Mapping Rules and Limitations

### 6.1 Multiple drugs and reactions

A FAERS report may contain multiple drugs and multiple reactions. The receiver schema contains singular `drug_name` and `adverse_event` fields.

Following Gauri's technical feedback:

- Create one output record per drug–reaction pair.
- Use the composite top-level `source_record_id` format:

  `<report_id>:<drug>:<reaction>`

Using a distinct composite source_record_id for each drug-reaction pair avoids reusing the same top-level identifier across different pairs from one report, addressing the receiver's reported conflict-detection behavior.

- Preserve the original report identifier in `provenance.source_record_id`.
- Do not discard additional drugs or reactions.

The resulting records represent reported information from the same source report. Creating separate drug–reaction records does not establish that a particular drug caused a particular reaction.

### 6.2 Data origin compatibility

The receiver schema requires `data_origin`.

The expected value for FAERS evidence is:

`REAL_WORLD`

However, AYUSHMAN's current validation rejects `REAL_WORLD`.

This is an unresolved receiver-side compatibility blocker.

The mapping must not silently replace `REAL_WORLD` with another value, omit the required field, or misrepresent the source origin.

A schema-owner decision or receiver-side compatibility resolution is required before successful integration can be claimed.

### 6.3 Drug identifiers

The inspected FAERS output does not establish a confirmed receiver-compatible drug identifier.

The field is optional according to Gauri's feedback.

Use `null` when an identifier is unavailable. Do not fabricate or infer identifiers solely from normalized drug names.

### 6.4 Event date

The event-date field is optional according to Gauri's feedback.

Use `null` when a confirmed event date is unavailable.

The retrieval timestamp must not be substituted for the event date.

### 6.5 Evidence type

`evidence_type` is a free-text field.

A candidate value is:

`SPONTANEOUS_ADVERSE_EVENT_REPORT`

This value still requires responsible-owner sign-off before it is treated as approved.

### 6.6 Source URL

`source_url` must contain a valid HTTP(S) URL.

The OpenFDA source endpoint may identify the API source without identifying an individual report.

Only an actual valid source URL should be populated. Do not fabricate report-specific URLs.

### 6.7 Raw record reference

`raw_record_reference` is a free-text field.

It should accurately identify the preserved raw OpenFDA report or its reference in the raw evidence artifact.

The reference must not imply that a separate report-specific URL exists when it does not.

### 6.8 Version, review and frequency metadata

The receiver's EvidenceRecord v1.1 schema does not provide fields for all producer-side version, duplicate, human-review and frequency metadata.

These details cannot be fully represented in the current v1.1 mapping without a schema change or an approved supplementary mechanism.

They must not be silently treated as transferred or preserved in the receiver record.

Any additional schema fields or supplementary metadata mechanism require separate approval.

## 7. Safety and Interpretation Boundaries

FAERS records represent spontaneous adverse-event reports.

- A report does not establish that a drug caused an event.
- Report counts do not represent incidence.
- Descriptive frequencies must not be interpreted as validated safety conclusions.
- Human review remains necessary.
- Records requiring review must not be used for automatic clinical or regulatory conclusions.
- Separate drug–reaction records must not be interpreted as proof of individual drug–reaction causality.

The proposed `REPORTED_ASSOCIATION` value must not be interpreted as confirmed causality.

## 8. Decisions and Approvals Required Before Implementation

The following items remain subject to the appropriate approval:

1. Formal schema-owner approval of the proposed mapping.
2. Resolution of the `REAL_WORLD` data-origin compatibility blocker.
3. Sign-off for the proposed free-text `evidence_type` value.
4. Confirmation of the final provenance values.
5. Confirmation of the raw record reference implementation.
6. Confirmation that the composite source-record identifier format is acceptable.
7. Approval of any supplementary mechanism or schema change required to preserve version, duplicate, review and frequency metadata.
8. Authorization to begin adapter implementation.

Gauri's technical review does not replace formal schema-owner approval.

## 9. Implementation and Review Status

| Item | Status |
|---|---|
| FAERS producer implementation | Completed |
| Producer-side contract v1.0.0 | Approved by Aman |
| Receiver schema v1.1 inspection | Completed |
| Technical mapping review by Gauri | Completed |
| Mapping corrections based on technical feedback | Documented in this revision |
| Formal schema-owner approval | Pending |
| `REAL_WORLD` compatibility | Unresolved blocker |
| `evidence_type` sign-off | Pending |
| Adapter implementation | Not started |
| Receiver schema changes | Not authorized |
| Integration verification | Pending |

## 10. Change Control

This document records the proposed mapping and the technical feedback received from Gauri.

It does not modify the approved producer-side contract, the receiver-side schema, or the existing FAERS implementation.

Technical review completion must not be represented as formal schema-owner approval.

No adapter implementation or receiver schema modification should begin until the required approvals and compatibility decisions have been obtained.
