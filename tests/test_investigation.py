import unittest
from databridge.app import Application


class InvestigationTests(unittest.TestCase):
    def setUp(self):
        self.app = Application()

    def test_db01_duplicate_key_conflict_not_silently_appended(self):
        self.app.runner.run("J1", "station-a", ["A,10"])
        self.app.runner.run("J2", "station-a", ["A,20"])
        summary = self.app.analytics.summary("station-a")
        self.assertEqual(summary["count"], 1)
        self.assertEqual(summary["total"], 10)

    def test_db01_invalid_line_reported_not_success(self):
        res = self.app.runner.run("J1", "station-a", ["A,10", "BAD_LINE"])
        self.assertNotEqual(res.status, "SUCCESS")

    def test_exact_duplicate_does_not_increase_total(self):
        self.app.runner.run("J1", "station-a", ["A,10"])
        res = self.app.runner.run("J2", "station-a", ["A,10"])
        self.assertEqual(res.status, "SUCCESS")
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 1, "total": 10})

    def test_negative_and_empty_id_rejected_with_errors(self):
        res = self.app.runner.run("J1", "station-a", [",10", "B,-5", "C,10"])
        self.assertEqual(res.status, "PARTIAL")
        self.assertEqual(res.imported, 1)
        self.assertEqual(len(res.errors), 2)

    def test_retry_after_failed_job_completes(self):
        first = self.app.runner.run("J17", "station-a", ["BAD"])
        self.assertEqual(first.status, "FAILED")
        second = self.app.runner.run("J17", "station-a", ["X,15"])
        self.assertEqual(second.status, "SUCCESS")
        self.assertEqual(self.app.analytics.summary("station-a")["total"], 15)

    def test_same_external_id_different_sources_allowed(self):
        self.app.runner.run("J1", "station-a", ["A,10"])
        self.app.runner.run("J2", "station-b", ["A,25"])
        self.assertEqual(self.app.analytics.summary("station-a")["total"], 10)
        self.assertEqual(self.app.analytics.summary("station-b")["total"], 25)

    def test_conflict_returns_partial_and_records_conflict(self):
        first = self.app.runner.run("J1", "station-a", ["A,10"])
        self.assertEqual(first.status, "SUCCESS")

        second = self.app.runner.run("J2", "station-a", ["A,20", "B,30"])
        self.assertEqual(second.status, "PARTIAL")
        self.assertEqual(second.imported, 1)
        self.assertEqual(len(second.conflicts), 1)
        self.assertEqual(self.app.analytics.summary("station-a"), {"count": 2, "total": 40})