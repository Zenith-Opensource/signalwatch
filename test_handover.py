
import unittest
import workflows


class HandoverTests(unittest.TestCase):

    def test_multiple_incidents(self):
        checks = [True, False, False, True, False, False]

        expected = {
            "total_incidents": 2,
            "incidents": [
                {"opened_at": 3, "cleared_at": 4},
                {"opened_at": 6, "cleared_at": None}
            ],
            "status": "open",
            "last_check": "failed"
        }

        self.assertEqual(workflows.handover_report(checks), expected)

    def test_no_incidents(self):
        checks = [True, True, True]

        expected = {
            "total_incidents": 0,
            "incidents": [],
            "status": "clear",
            "last_check": "passed"
        }

        self.assertEqual(workflows.handover_report(checks), expected)

    def test_incident_stays_open(self):
        checks = [False, False, False]

        expected = {
            "total_incidents": 1,
            "incidents": [
                {"opened_at": 2, "cleared_at": None}
            ],
            "status": "open",
            "last_check": "failed"
        }

        self.assertEqual(workflows.handover_report(checks), expected)

    def test_empty_checks(self):
        checks = []

        expected = {
            "total_incidents": 0,
            "incidents": [],
            "status": "no_checks",
            "last_check": None
        }

        self.assertEqual(workflows.handover_report(checks), expected)

    def test_isolated_failures(self):
        checks = [False, True, False]

        expected = {
            "total_incidents": 0,
            "incidents": [],
            "status": "clear",
            "last_check": "failed"
        }

        self.assertEqual(workflows.handover_report(checks), expected)


if __name__ == "__main__":
    unittest.main()
