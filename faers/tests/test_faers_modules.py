import unittest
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


if __name__ == "__main__":
    unittest.main()
