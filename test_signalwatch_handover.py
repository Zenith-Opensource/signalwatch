"""Regression tests for the incident timeline and the shift handover feature."""
import unittest
from handover import handover, timeline_actions
from product import evaluate

F, T = False, True


class TimelineAndHandover(unittest.TestCase):
    ROWS = [(503, 140), (None, -1), (200, 510), (503, 180), (503, 160)]

    def test_timeline_actions(self):
        self.assertEqual(timeline_actions([F, F, T, F, F]),
                         ["First failure", "Open incident 1", "Close incident 1",
                          "First failure", "Open incident 2"])

    def test_handover_open(self):
        h = handover(self.ROWS)
        self.assertEqual((h["total"], h["open"], h["opened_at"]), (2, True, 5))
        self.assertIn("OPEN incident 2", h["text"])
        self.assertIn("check 5", h["text"])

    def test_handover_closed(self):
        h = handover(self.ROWS[:3])
        self.assertFalse(h["open"])
        self.assertIn("No open incident", h["text"])

    def test_handover_edge_single_trailing_failure(self):
        h = handover([(200, 10), (503, 10)])
        self.assertIn("One more failure opens an incident", h["text"])

    def test_handover_empty_rejected(self):
        with self.assertRaises(ValueError):
            handover([])

    def test_product_page_data(self):
        tables = evaluate({"checks": [["503", "140"], ["timeout", "-1"], ["200", "510"], ["503", "180"], ["503", "160"]]})
        self.assertEqual(tables[0][2][0][:2], (2, "Open (since check 5)"))
        self.assertEqual(tables[2][2][2][3:], ("slow", "Close incident 1"))


if __name__ == "__main__":
    unittest.main()
    