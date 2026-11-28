"""Regression tests for SignalWatch fixes, incident timeline, and triage studio."""

import unittest

import app
import product
import workflows


class WorkflowBoundaryRegressionTests(unittest.TestCase):
    def test_health_boundaries(self):
        self.assertEqual(workflows.health(200, 500), "healthy")
        self.assertEqual(workflows.health(200, 501), "slow")
        self.assertEqual(workflows.health(199, 50), "error")
        self.assertEqual(workflows.health(300, 50), "error")
        self.assertEqual(workflows.health(None, 0), "timeout")
        self.assertEqual(workflows.health(200, 201, slow_threshold=200), "slow")

    def test_peak_boundaries(self):
        self.assertIsNone(workflows.peak([]))
        self.assertIsNone(workflows.peak([900, -1, -5, -2]))
        self.assertEqual(workflows.peak([0, -1, -2]), 0)
        self.assertEqual(workflows.peak([-1, 42]), 42)

    def test_incidents_boundaries(self):
        self.assertEqual(workflows.incidents([]), 0)
        self.assertEqual(workflows.incidents([False]), 0)
        self.assertEqual(workflows.incidents([False, True, False, True, False]), 0)
        self.assertEqual(workflows.incidents([False, False, False, False]), 1)
        self.assertEqual(workflows.incidents([False, False, True, False, False]), 2)


class IncidentTimelineTests(unittest.TestCase):
    def test_open_and_recovery_actions_normal(self):
        report = workflows.analyze_incidents([False, False, True, False, False])
        self.assertEqual(report["total_incidents"], 2)
        self.assertEqual(report["open_incidents"], 1)
        self.assertEqual(report["current_status"], "OPEN")
        self.assertEqual(
            report["actions"],
            ["—", "Incident #1 opened", "Incident #1 recovered", "—", "Incident #2 opened"],
        )
        self.assertEqual(report["incidents"][0]["status"], "Resolved")
        self.assertEqual(report["incidents"][0]["recovered_at"], 3)
        self.assertEqual(report["incidents"][1]["status"], "Open")
        self.assertIsNone(report["incidents"][1]["recovered_at"])

    def test_ongoing_outage_and_recovery_metadata(self):
        report = workflows.analyze_incidents([True, False, False, False, True])
        self.assertEqual(report["total_incidents"], 1)
        self.assertEqual(report["open_incidents"], 0)
        self.assertEqual(report["current_status"], "CLEAR")
        self.assertEqual(
            report["actions"],
            ["—", "—", "Incident #1 opened", "Incident #1 ongoing", "Incident #1 recovered"],
        )
        incident = report["incidents"][0]
        self.assertEqual(incident["started_at"], 2)
        self.assertEqual(incident["opened_at"], 3)
        self.assertEqual(incident["last_failed_at"], 4)
        self.assertEqual(incident["recovered_at"], 5)
        self.assertEqual(incident["failed_checks"], 3)


class TriageStudioFeatureTests(unittest.TestCase):
    def test_analyze_replay_default_scenario(self):
        rows = [["503", "140"], ["timeout", "-1"], ["200", "510"], ["503", "180"], ["503", "160"]]
        replay = product.analyze_replay({"checks": rows})
        self.assertEqual(replay["total_incidents"], 2)
        self.assertEqual(replay["open_incidents"], 1)
        self.assertEqual(replay["recent_peak"], 510)
        self.assertEqual(replay["slow_count"], 1)
        self.assertEqual(replay["availability_pct"], 20.0)
        self.assertEqual(replay["triage"]["level"], "critical")

    def test_custom_threshold_and_timeline_filter(self):
        rows = [["200", "150"], ["200", "250"], ["503", "120"], ["503", "130"]]
        replay = product.analyze_replay({"checks": rows}, slow_threshold=200, filter_mode="incidents")
        self.assertEqual(replay["timeline"][1]["health"], "slow")
        self.assertEqual(len(replay["filtered_timeline"]), 1)
        self.assertEqual(replay["filtered_timeline"][0]["check"], 4)
        self.assertEqual(replay["filtered_timeline"][0]["action"], "Incident #1 opened")

    def test_all_invalid_latencies_boundary(self):
        rows = [["200", "-1"], ["timeout", "-1"], ["200", "-5"]]
        replay = product.analyze_replay({"checks": rows})
        self.assertIsNone(replay["recent_peak"])
        self.assertEqual(replay["recent_peak_label"], "No valid reading")
        self.assertEqual(replay["triage"]["level"], "watch")

    def test_threshold_validation_boundaries(self):
        self.assertEqual(product.parse_threshold("1"), 1)
        self.assertEqual(product.parse_threshold("60000"), 60000)
        self.assertEqual(product.parse_threshold(""), 500)
        for bad in ("0", "-10", "60001", "fast"):
            with self.assertRaises(ValueError):
                product.parse_threshold(bad)

    def test_evaluate_returns_summary_and_timeline_tables(self):
        rows = [["200", "120"], ["503", "140"], ["503", "160"], ["200", "520"]]
        tables = product.evaluate({"checks": rows})
        self.assertEqual(len(tables), 2)
        summary_title, summary_headers, summary_rows = tables[0]
        self.assertEqual(summary_title, "Replay summary")
        self.assertIn("Current open status", summary_headers)
        self.assertEqual(summary_rows[0][0], 1)
        self.assertEqual(summary_rows[0][1], "CLEAR (0 open)")
        timeline_title, timeline_headers, timeline_rows = tables[1]
        self.assertEqual(timeline_title, "Check timeline")
        self.assertIn("Incident action", timeline_headers)
        self.assertEqual(timeline_rows[2][4], "Incident #1 opened")
        self.assertEqual(timeline_rows[3][4], "Incident #1 recovered")

    def test_app_render_presets_and_escaping(self):
        html_default = app.render({})
        self.assertIn("OPEN (1 active)", html_default)
        self.assertNotIn("triage-banner", html_default)
        self.assertIn("Signal strip", html_default)
        self.assertIn("Incident ledger", html_default)

        html_preset = app.render({"preset": "flapping"})
        self.assertIn("CLEAR (0 open)", html_preset)

        html_xss = app.render({"checks": "<script>alert(1)</script>,100"})
        self.assertIn("Check your input", html_xss)
        self.assertNotIn("<script>alert(1)</script>", html_xss)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", html_xss)


if __name__ == "__main__":
    unittest.main()
