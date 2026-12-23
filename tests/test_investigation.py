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