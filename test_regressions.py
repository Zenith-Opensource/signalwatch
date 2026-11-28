"""Regression coverage for the three issue boundaries and incident timeline feature."""

import unittest

from product import evaluate
from workflows import health, incidents, peak


class BoundaryRegressionTests(unittest.TestCase):
    def test_exact_threshold_and_latest_window(self):
        self.assertEqual(health(299, 500), "healthy")
        self.assertEqual(peak([900, 1, 2, 3]), 3)

    def test_second_failure_opens_and_next_success_recovers(self):
        self.assertEqual(incidents([True, False, False, True]), 1)

    def test_replay_shows_actions_total_current_state_and_breakdown(self):
        tables = evaluate({'checks': [
            ['200', '500'], ['503', '80'], ['timeout', '-1'], ['200', '40'],
        ]})
        self.assertEqual(tables[0][2], [(1, 'No open incident', '80 ms', 2)])
        self.assertEqual(tables[1][2], [(2, 0, 1, 1)])
        self.assertEqual(
            tables[2][2],
            [
                (1, 200, 500, 'healthy', '—'),
                (2, 503, 80, 'error', '—'),
                (3, 'timeout', -1, 'timeout', 'Incident opened'),
                (4, 200, 40, 'healthy', 'Recovered'),
            ],
        )
