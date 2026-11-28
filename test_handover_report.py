import unittest
from product import build_handover_report
from workflows import incident_timeline


class HandoverReportTests(unittest.TestCase):

    def test_open_incident_report(self):
        checks = [
            (503, 140),
            (None, -1),
            (200, 510),
            (503, 180),
            (503, 160)
        ]

        flags = [
            False, False, True, False, False
        ]

        timeline = incident_timeline(flags)

        result = build_handover_report(
            checks, flags, timeline
        )

        self.assertIn("Incident #2 is OPEN", result)
        self.assertIn("started at check 5", result)
        self.assertIn("HTTP 503", result)

    def test_no_active_incident(self):
        checks = [(200, 150), (200, 200)]
        flags = [True, True]
        timeline = incident_timeline(flags)

        result = build_handover_report(
            checks, flags, timeline
        )

        self.assertIn("No active incidents", result)

    def test_empty_input(self):
        result = build_handover_report([], [], [])

        self.assertEqual(
            result,
            "No checks recorded. Service state cannot be determined."
        )


if __name__ == "__main__":
    unittest.main()
    