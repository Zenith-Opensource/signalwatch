"""Original regression tests for the three workflow fixes."""
import unittest
import workflows

F, T = False, True


class HealthRegression(unittest.TestCase):
    def test_boundary_500_is_healthy_501_is_slow(self):
        self.assertEqual(workflows.health(204, 500), "healthy")
        self.assertEqual(workflows.health(204, 501), "slow")

    def test_timeout_and_error(self):
        self.assertEqual(workflows.health(None, 10), "timeout")
        self.assertEqual(workflows.health(199, 10), "error")
        self.assertEqual(workflows.health(300, 10), "error")


class PeakRegression(unittest.TestCase):
    def test_window_before_filter(self):
        self.assertEqual(workflows.peak([800, -1, -2, -3]), None)
        self.assertEqual(workflows.peak([900, -1, 40, 0]), 40)
        self.assertEqual(workflows.peak([900, -3, -2, -1]), None)

    def test_zero_valid_and_empty(self):
        self.assertEqual(workflows.peak([0]), 0)
        self.assertIsNone(workflows.peak([]))


class IncidentRegression(unittest.TestCase):
    def test_isolated_failure_is_not_incident(self):
        self.assertEqual(workflows.incidents([F, T, F]), 0)

    def test_guide_scenario(self):
        self.assertEqual(workflows.incident_events([F, F, T, F, F]),
                         [(2, "open"), (3, "close"), (5, "open")])
        self.assertEqual(workflows.incidents([F, F, T, F, F]), 2)

    def test_long_run_is_one_incident(self):
        self.assertEqual(workflows.incidents([F] * 6 + [T]), 1)

    def test_empty(self):
        self.assertEqual(workflows.incidents([]), 0)


if __name__ == "__main__":
    unittest.main()