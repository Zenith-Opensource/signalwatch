
import unittest

from workflows import incident_timeline


class IncidentTimelineTests(unittest.TestCase):

    def test_two_incidents_with_recovery(self):
        result = incident_timeline(
            [False, False, True, False, False]
        )

        self.assertEqual(len(result), 2)

        self.assertEqual(result[0]["opened_at"], 2)
        self.assertEqual(result[0]["recovered_at"], 3)
        self.assertEqual(result[0]["status"], "CLOSED")

        self.assertEqual(result[1]["opened_at"], 5)
        self.assertIsNone(result[1]["recovered_at"])
        self.assertEqual(result[1]["status"], "OPEN")

    def test_isolated_failure(self):
        result = incident_timeline(
            [False, True, False]
        )

        self.assertEqual(result, [])

    def test_continuous_failures_are_one_incident(self):
        result = incident_timeline(
            [False, False, False, False, True]
        )

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["opened_at"], 2)
        self.assertEqual(result[0]["recovered_at"], 5)

    def test_all_healthy(self):
        result = incident_timeline(
            [True, True, True]
        )

        self.assertEqual(result, [])

    def test_empty_input(self):
        result = incident_timeline([])

        self.assertEqual(result, [])


if __name__ == "__main__":
    unittest.main()
