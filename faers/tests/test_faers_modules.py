import json
import tempfile
from pathlib import Path
import unittest
from datetime import datetime, timezone
from faers.pipeline import run_faers_pipeline
from unittest.mock import patch, Mock

from faers.ingestion import fetch_faers_reports
from faers.normalization import normalize_term, normalize_faers_report
from faers.version_handling import (
    extract_report_metadata,
    inspect_report_versions,
)
from faers.analysis import generate_descriptive_aggregates
from faers.review_flags import generate_review_flags


class TestFAERSModules(unittest.TestCase):

    def setUp(self):
        self.report = {
            "safetyreportid": "TEST001",
            "safetyreportversion": "1",
            "patient": {
                "drug": [
                    {"medicinalproduct": "TEST DRUG"}
                ],
                "reaction": [
                    {"reactionmeddrapt": "HEADACHE"}
                ]
            }
        }

    def test_normalize_term(self):
        self.assertEqual(normalize_term("  TEST Drug  "), "test drug")
        self.assertIsNone(normalize_term(""))

    def test_normalize_faers_report(self):
        result = normalize_faers_report(self.report)

        self.assertEqual(result["report_id"], "TEST001")
        self.assertEqual(
            result["drugs"][0]["normalized_term"],
            "test drug"
        )
        self.assertEqual(
            result["reactions"][0]["normalized_term"],
            "headache"
        )
        self.assertFalse(result["review_required"])

    def test_missing_report_version_flag(self):
        report = {"safetyreportid": "TEST002"}

        result = extract_report_metadata(report)

        self.assertIn(
            "MISSING_REPORT_VERSION",
            result["review_flags"]
        )

    def test_potential_duplicate_reference_flag(self):
        report = {
            "safetyreportid": "TEST003",
            "safetyreportversion": "1",
            "reportduplicate": {
                "duplicatesource": "TEST SOURCE",
                "duplicatenumb": "123"
            }
        }

        result = extract_report_metadata(report)

        self.assertIn(
            "POTENTIAL_DUPLICATE_CASE_REFERENCE",
            result["review_flags"]
        )

    def test_repeated_report_id_detection(self):
        reports = [
            self.report,
            self.report.copy()
        ]

        results = inspect_report_versions(reports)

        self.assertIn(
            "REPEATED_REPORT_ID_IN_RETRIEVED_BATCH",
            results[1]["review_flags"]
        )

    def test_descriptive_aggregates(self):
        normalized = [
            normalize_faers_report(self.report)
        ]

        result = generate_descriptive_aggregates(normalized)

        self.assertEqual(result["reports_processed"], 1)
        self.assertEqual(result["unique_report_ids"], 1)
        self.assertEqual(
            result["drug_term_frequency"]["test drug"],
            1
        )
        self.assertEqual(
            result["reaction_term_frequency"]["headache"],
            1
        )

    def test_review_flags(self):
        normalized = [
            normalize_faers_report(self.report)
        ]
        versions = inspect_report_versions([self.report])

        result = generate_review_flags(
            [self.report],
            normalized,
            versions
        )

        self.assertEqual(result["reports_requiring_review"], 0)
        self.assertEqual(result["review_queue"], [])
    def test_pipeline_combines_normalization_and_version_review_status(self):
        reports = [
            {
                "safetyreportid": "TEST_MISSING_VERSION",
                "patient": {
                    "drug": [{"medicinalproduct": "TEST DRUG"}],
                    "reaction": [{"reactionmeddrapt": "HEADACHE"}]
                }
            },
            {
                "safetyreportid": "TEST_DUPLICATE",
                "safetyreportversion": "1",
                "reportduplicate": {
                    "duplicatesource": "TEST SOURCE",
                    "duplicatenumb": "123"
                },
                "patient": {
                    "drug": [{"medicinalproduct": "TEST DRUG"}],
                    "reaction": [{"reactionmeddrapt": "HEADACHE"}]
                }
            }
        ]

        mock_ingestion = {
            "source": "FDA OpenFDA",
            "source_endpoint": "https://api.fda.gov/drug/event.json",
            "request_url": "https://api.fda.gov/drug/event.json?limit=2&skip=0",
            "raw_response_text": json.dumps({
                "meta": {"last_updated": "2026-10-28"},
                "results": reports
            }),
            "retrieval_timestamp": "2026-12-25T00:00:00+00:00",
            "query_parameters": {"limit": 2, "skip": 0},
            "api_last_updated": "2026-10-28",
            "total_matching_records": 2,
            "records_retrieved": 2,
            "reports": reports,
            "limitations": ["Test data only."]
        }

        with tempfile.TemporaryDirectory() as temp_dir:
            output_path = Path(temp_dir) / "test_output.json"

            with patch(
                "faers.pipeline.fetch_faers_reports",
                return_value=mock_ingestion
            ):
                result = run_faers_pipeline(
                    limit=2,
                    output_path=str(output_path)
                )

            with output_path.open("r", encoding="utf-8") as file:
                output = json.load(file)

            verification_path = output_path.parent / "final_verification.json"
            raw_evidence_path = output_path.parent / "raw_openfda_evidence.json"

            with verification_path.open("r", encoding="utf-8") as file:
                verification = json.load(file)

            with raw_evidence_path.open("r", encoding="utf-8") as file:
                raw_evidence = json.load(file)

        self.assertEqual(
            output["source_metadata"]["retrieval_timestamp"],
            verification["source_metadata"]["retrieval_timestamp"]
        )
        self.assertEqual(
            output["source_metadata"]["retrieval_timestamp"],
            raw_evidence["retrieval_timestamp"]
        )
        self.assertEqual(
            output["normalized_reports"],
            verification["normalized_reports"]
        )
        self.assertEqual(raw_evidence["records_retrieved"], 2)
        self.assertTrue(raw_evidence["raw_response_sha256"])

        self.assertEqual(result["pipeline_status"], "COMPLETED")

        normalized = output["normalized_reports"]

        self.assertEqual(len(normalized), 2)

        self.assertTrue(normalized[0]["review_required"])
        self.assertTrue(normalized[0]["version_review_required"])
        self.assertIn(
            "MISSING_REPORT_VERSION",
            normalized[0]["review_flags"]
        )

        self.assertTrue(normalized[1]["review_required"])
        self.assertTrue(normalized[1]["version_review_required"])
        self.assertIn(
            "POTENTIAL_DUPLICATE_CASE_REFERENCE",
            normalized[1]["review_flags"]
        )

        self.assertEqual(
            output["human_review"]["reports_requiring_review"],
            2
        )
    def test_ingestion_rejects_invalid_limit(self):
        with self.assertRaises(ValueError):
            fetch_faers_reports(limit=1001)

    def test_ingestion_uses_mock_response(self):
        mock_response = Mock()
        mock_response.read.return_value = (
            b'{"meta":{"results":{"total":1}},'
            b'"results":[{"safetyreportid":"TEST001"}]}'
        )
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)

        with patch("faers.ingestion.urlopen", return_value=mock_response):
            result = fetch_faers_reports(limit=1)

        self.assertEqual(result["records_retrieved"], 1)
        self.assertEqual(
            result["reports"][0]["safetyreportid"],
            "TEST001"
        )
        self.assertEqual(result["source"], "FDA OpenFDA")



    def test_ingestion_handles_http_error(self):
        from urllib.error import HTTPError

        error = HTTPError(
            "https://api.fda.gov/drug/event.json",
            500,
            "Server Error",
            None,
            None
        )

        with patch("faers.ingestion.urlopen", side_effect=error):
            with self.assertRaisesRegex(RuntimeError, "HTTP error 500"):
                fetch_faers_reports(limit=1)

    def test_ingestion_handles_network_timeout(self):
        with patch(
            "faers.ingestion.urlopen",
            side_effect=TimeoutError("Request timed out")
        ):
            with self.assertRaisesRegex(RuntimeError, "request failed"):
                fetch_faers_reports(limit=1)

    def test_ingestion_rejects_malformed_json(self):
        mock_response = Mock()
        mock_response.read.return_value = b'{"meta": invalid json'
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)

        with patch("faers.ingestion.urlopen", return_value=mock_response):
            with self.assertRaisesRegex(ValueError, "invalid JSON"):
                fetch_faers_reports(limit=1)

    def test_ingestion_rejects_invalid_response_structures(self):
        invalid_responses = [
            "[]",
            '{"meta": [], "results": []}',
            '{"meta": {}, "results": {}}',
            '{"meta": {"results": []}, "results": []}'
        ]

        for response_text in invalid_responses:
            with self.subTest(response=response_text):
                mock_response = Mock()
                mock_response.read.return_value = response_text.encode("utf-8")
                mock_response.__enter__ = Mock(return_value=mock_response)
                mock_response.__exit__ = Mock(return_value=False)

                with patch(
                    "faers.ingestion.urlopen",
                    return_value=mock_response
                ):
                    with self.assertRaises(ValueError):
                        fetch_faers_reports(limit=1)

    def test_ingestion_accepts_empty_results(self):
        mock_response = Mock()
        mock_response.read.return_value = (
            b'{"meta":{"results":{"total":0}}, "results":[]}'
        )
        mock_response.__enter__ = Mock(return_value=mock_response)
        mock_response.__exit__ = Mock(return_value=False)

        with patch("faers.ingestion.urlopen", return_value=mock_response):
            result = fetch_faers_reports(limit=1)

        self.assertEqual(result["records_retrieved"], 0)
        self.assertEqual(result["reports"], [])
        self.assertEqual(result["total_matching_records"], 0)

    def test_duplicate_indicator_and_reference_are_handled_separately(self):
        report = {
            "safetyreportid": "TEST_DUPLICATE_FIELDS",
            "safetyreportversion": "2",
            "duplicate": "1",
            "reportduplicate": {
                "duplicatesource": "TEST SOURCE",
                "duplicatenumb": "REF123"
            }
        }

        result = extract_report_metadata(report)

        self.assertEqual(result["duplicate_indicator"], "1")
        self.assertEqual(
            result["duplicate_reference"]["duplicatesource"],
            "TEST SOURCE"
        )
        self.assertEqual(result["duplicate_number"], "REF123")
        self.assertIn(
            "POTENTIAL_DUPLICATE_CASE_REFERENCE",
            result["review_flags"]
        )

    def test_duplicate_indicator_one_alone_does_not_require_review(self):
        report = {
            "safetyreportid": "TEST_PREVIOUS_VERSION",
            "safetyreportversion": "2",
            "duplicate": "1"
        }

        result = extract_report_metadata(report)

        self.assertEqual(result["duplicate_indicator"], "1")
        self.assertIsNone(result["duplicate_reference"])
        self.assertFalse(result["review_required"])
        self.assertEqual(result["review_flags"], [])

    def test_unexpected_duplicate_indicator_is_flagged(self):
        report = {
            "safetyreportid": "TEST_INVALID_INDICATOR",
            "safetyreportversion": "1",
            "duplicate": "unexpected"
        }

        result = extract_report_metadata(report)

        self.assertEqual(
            result["duplicate_indicator"],
            "unexpected"
        )
        self.assertIn(
            "UNEXPECTED_DUPLICATE_INDICATOR",
            result["review_flags"]
        )

    def test_invalid_duplicate_reference_is_flagged(self):
        report = {
            "safetyreportid": "TEST_INVALID_REFERENCE",
            "safetyreportversion": "1",
            "reportduplicate": "invalid reference"
        }

        result = extract_report_metadata(report)

        self.assertIsNone(result["duplicate_reference"])
        self.assertIn(
            "INVALID_DUPLICATE_REFERENCE",
            result["review_flags"]
        )

    def test_retrieval_timestamp_is_recorded_after_response_read(self):
        events = []
        fixed_timestamp = datetime(
            2026, 12, 25, 11, 29, 13, tzinfo=timezone.utc
        )

        payload = {
            "meta": {"results": {"total": 0}},
            "results": []
        }

        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)

        def read_response():
            events.append("body_read")
            return json.dumps(payload).encode("utf-8")

        response.read.side_effect = read_response

        with patch(
            "faers.ingestion.urlopen",
            return_value=response
        ), patch("faers.ingestion.datetime") as mock_datetime:

            mock_datetime.now.side_effect = lambda tz: (
                events.append("timestamp_recorded") or fixed_timestamp
            )

            result = fetch_faers_reports(limit=1, skip=0)

        self.assertEqual(
            events,
            ["body_read", "timestamp_recorded"]
        )
        self.assertEqual(
            result["retrieval_timestamp"],
            fixed_timestamp.isoformat()
        )
        mock_datetime.now.assert_called_once_with(timezone.utc)
if __name__ == "__main__":
    unittest.main()






