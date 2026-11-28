import unittest
import workflows
import product


class RegressionAndFeatureTests(unittest.TestCase):
    def test_health_boundary_2xx_and_500ms(self):
        self.assertEqual(workflows.health(204, 500), "healthy")
        self.assertEqual(workflows.health(204, 501), "slow")
        self.assertEqual(workflows.health(None, -1), "timeout")
        self.assertEqual(workflows.health(429, 120), "error")

    def test_peak_window_vs_valid_values(self):
        # Last 3 positions are [-1, -2, -3], so 800 is outside the 3-check window
        self.assertIsNone(workflows.peak([800, -1, -2, -3]))
        # Zero is a valid non-negative latency
        self.assertEqual(workflows.peak([900, -1, 0, -2]), 0)

    def test_incidents_isolated_failure_and_slow_recovery(self):
        # Isolated failures never open an incident
        self.assertEqual(workflows.incidents([False, True, False]), 0)
        # Two separate runs of 2+ failures count as 2 incidents
        self.assertEqual(workflows.incidents([False, False, True, False, False]), 2)

    def test_handover_feature_normal_open_incident(self):
        checks = [(503, 140), (None, -1), (200, 510), (503, 180), (503, 160)]
        brief = product.build_handover(checks)
        self.assertEqual(brief["decision"], "Escalate now")
        self.assertIn("Incident 2", brief["active_incident"])
        self.assertIn("Check 5", brief["last_check"])

    def test_handover_feature_edge_cases(self):
        # Empty input edge case
        empty_brief = product.build_handover([])
        self.assertEqual(empty_brief["decision"], "No data")

        # All timeouts / negative latencies edge case
        all_timeout = product.build_handover([(None, -1), (None, -1)])
        self.assertEqual(all_timeout["decision"], "Escalate now")
        self.assertIn("No valid reading", all_timeout["note"])


if __name__ == "__main__":
    unittest.main()