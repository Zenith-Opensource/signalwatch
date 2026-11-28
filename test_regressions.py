"""Regression tests for SignalWatch fixes, timeline actions, breakdown, and HTTP handler."""

from http.server import ThreadingHTTPServer
import io
from pathlib import Path
import subprocess
import sys
import unittest
import urllib.parse

import app
import inputs
import product
import workflows


class RegressionTests(unittest.TestCase):
    def test_health_boundaries(self):
        self.assertEqual(workflows.health(None, 0), "timeout")
        self.assertEqual(workflows.health(199, 10), "error")
        self.assertEqual(workflows.health(200, 500), "healthy")
        self.assertEqual(workflows.health(299, 500), "healthy")
        self.assertEqual(workflows.health(200, 501), "slow")
        self.assertEqual(workflows.health(300, 10), "error")

    def test_peak_boundaries(self):
        self.assertIsNone(workflows.peak([]))
        self.assertIsNone(workflows.peak([-1, -2, -3]))
        self.assertEqual(workflows.peak([0, -1, 0]), 0)
        self.assertEqual(workflows.peak([999, 10, -1, 20]), 20)

    def test_incidents_boundaries(self):
        self.assertEqual(workflows.incidents([]), 0)
        self.assertEqual(workflows.incidents([False]), 0)
        self.assertEqual(workflows.incidents([False, False]), 1)
        self.assertEqual(workflows.incidents([False, True, False]), 0)
        self.assertEqual(workflows.incidents([False, False, True, False, False, False]), 2)
        self.assertEqual(workflows.incidents([True, False, False, True]), 1)

    def test_incident_timeline_actions_and_open_state(self):
        actions, open_now = workflows.incident_timeline([False, True, False, False, False, True])
        self.assertEqual(actions, ["warning", None, "warning", "open", "ongoing", "recovered"])
        self.assertFalse(open_now)

        actions_open, still_open = workflows.incident_timeline([True, False, False])
        self.assertEqual(actions_open, [None, "warning", "open"])
        self.assertTrue(still_open)

        empty_actions, empty_open = workflows.incident_timeline([])
        self.assertEqual(empty_actions, [])
        self.assertFalse(empty_open)

    def test_health_breakdown_normal_and_empty(self):
        summary = workflows.health_breakdown([
            (503, 140),
            (None, -1),
            (200, 510),
            (200, 120),
        ])
        self.assertEqual(summary["total"], 4)
        self.assertEqual(
            summary["counts"],
            {"healthy": 1, "slow": 1, "error": 1, "timeout": 1},
        )
        self.assertAlmostEqual(summary["availability"], 50.0)
        self.assertAlmostEqual(summary["avg_latency"], (140 + 510 + 120) / 3)

        empty_summary = workflows.health_breakdown([])
        self.assertEqual(empty_summary["total"], 0)
        self.assertAlmostEqual(empty_summary["availability"], 0.0)
        self.assertIsNone(empty_summary["avg_latency"])

    def test_product_evaluate_timeline_and_breakdown(self):
        tables = dict((title, (headers, rows)) for title, headers, rows in product.evaluate({
            "checks": [
                ["503", "140"],
                ["timeout", "-1"],
                ["200", "510"],
                ["503", "180"],
                ["503", "160"],
            ]
        }))
        summary_headers, summary_rows = tables["Replay summary"]
        self.assertEqual(
            summary_headers,
            ["Total incidents", "Current open status", "Recent peak", "Avg valid latency", "2xx availability"],
        )
        self.assertEqual(summary_rows, [(2, "Open", "510 ms", "247.5 ms", "20.0%")])

        _, breakdown_rows = tables["Health breakdown"]
        self.assertEqual(
            breakdown_rows,
            [
                ("healthy", 0, "0.0%"),
                ("slow", 1, "20.0%"),
                ("error", 3, "60.0%"),
                ("timeout", 1, "20.0%"),
            ],
        )

        _, timeline_rows = tables["Check timeline"]
        self.assertEqual(
            timeline_rows,
            [
                (1, 503, 140, "error", "1st failure (watching)"),
                (2, "timeout", -1, "timeout", "Incident opened"),
                (3, 200, 510, "slow", "Incident recovered"),
                (4, 503, 180, "error", "1st failure (watching)"),
                (5, 503, 160, "error", "Incident opened"),
            ],
        )

    def test_product_evaluate_boundary_single_failure_clear(self):
        tables = dict((title, rows) for title, _, rows in product.evaluate({
            "checks": [["timeout", "-1"]]
        }))
        self.assertEqual(tables["Replay summary"], [(0, "Clear", "No valid reading", "No valid reading", "0.0%")])
        self.assertEqual(tables["Check timeline"], [(1, "timeout", -1, "timeout", "1st failure (watching)")])

    def test_app_render_badges_and_error_handling(self):
        html = app.render({})
        self.assertIn("badge badge-error", html)
        self.assertIn("Incident opened", html)
        self.assertIn("Health breakdown", html)
        self.assertIn("Status &amp; incident guide", html)

        bad_html = app.render({"checks": "999,100"})
        self.assertIn("Check your input", bad_html)
        self.assertIn("status must be 100", bad_html)

        xss_html = app.render({"checks": "<script>alert(1)</script>,100"})
        self.assertNotIn("<script>alert(1)</script>", xss_html)
        self.assertIn("&lt;script&gt;alert(1)&lt;/script&gt;", xss_html)

    def test_inputs_and_status_boundaries(self):
        self.assertEqual(product.status("100"), 100)
        self.assertEqual(product.status("599"), 599)
        self.assertIsNone(product.status("TIMEOUT"))
        with self.assertRaises(ValueError):
            product.status("99")
        with self.assertRaises(ValueError):
            product.status("600")
        with self.assertRaises(ValueError):
            inputs.parse([["200"]], [product.status, int], "Recorded checks")
        self.assertEqual(inputs.whole("0"), 0)
        with self.assertRaises(ValueError):
            inputs.whole("-1")
        self.assertTrue(inputs.yesno("YES"))
        self.assertFalse(inputs.yesno("no"))
        with self.assertRaises(ValueError):
            inputs.yesno("maybe")

    def test_app_handler_routes_and_errors(self):
        def make_handler(method_path, headers=None, body=b""):
            h = app.Handler.__new__(app.Handler)
            h.path = method_path
            h.headers = headers or {}
            h.rfile = io.BytesIO(body)
            h.wfile = io.BytesIO()
            statuses = []
            resp_headers = {}
            h.send_response = lambda code: statuses.append(code)
            h.send_header = lambda k, v: resp_headers.__setitem__(k, v)
            h.end_headers = lambda: None
            h.send_error = lambda code, message=None: statuses.append(code)
            return h, statuses, resp_headers

        h, statuses, hdrs = make_handler("/?replay=1")
        h.do_GET()
        self.assertEqual(statuses, [200])
        self.assertEqual(hdrs.get("X-Content-Type-Options"), "nosniff")
        self.assertIn("default-src 'self'", hdrs.get("Content-Security-Policy", ""))
        self.assertEqual(hdrs.get("Referrer-Policy"), "no-referrer")
        self.assertEqual(hdrs.get("Cache-Control"), "no-store")
        self.assertEqual(app.Handler.timeout, 10)
        self.assertIn("SignalWatch", h.wfile.getvalue().decode("utf-8"))

        h, statuses, _ = make_handler("/style.css?v=1")
        h.do_GET()
        self.assertEqual(statuses, [200])
        self.assertIn(".badge-healthy", h.wfile.getvalue().decode("utf-8"))

        h, statuses, _ = make_handler("/unknown")
        h.do_GET()
        self.assertEqual(statuses, [404])

        h, statuses, _ = make_handler("/", headers={})
        h.do_POST()
        self.assertEqual(statuses, [411])

        h, statuses, _ = make_handler("/", headers={"Content-Length": "-5"})
        h.do_POST()
        self.assertEqual(statuses, [400])

        h, statuses, _ = make_handler("/", headers={"Content-Length": "64001"})
        h.do_POST()
        self.assertEqual(statuses, [413])

        h, statuses, _ = make_handler("/", headers={"Content-Length": "0"}, body=b"")
        h.do_POST()
        self.assertEqual(statuses, [200])
        self.assertIn("enter 1 to 200 complete rows", h.wfile.getvalue().decode("utf-8"))

        payload = urllib.parse.urlencode({"checks": "200,120\n503,180\ntimeout,-1\n200,520"}).encode("utf-8")
        h, statuses, _ = make_handler("/", headers={"Content-Length": str(len(payload))}, body=payload)
        h.do_POST()
        self.assertEqual(statuses, [200])
        post_html = h.wfile.getvalue().decode("utf-8")
        self.assertIn("Incident recovered", post_html)
        self.assertIn("520 ms", post_html)

        h, statuses, _ = make_handler(
            "/",
            headers={"Host": "127.0.0.1:8765", "Origin": "https://evil.example", "Content-Length": str(len(payload))},
            body=payload,
        )
        h.do_POST()
        self.assertEqual(statuses, [403])

        h, statuses, _ = make_handler(
            "/",
            headers={"Host": "127.0.0.1:8765", "Origin": "http://127.0.0.1:8765", "Content-Length": str(len(payload))},
            body=payload,
        )
        h.do_POST()
        self.assertEqual(statuses, [200])

    def test_create_server_is_threaded_loopback(self):
        server = app.create_server(0)
        try:
            self.assertIsInstance(server, ThreadingHTTPServer)
            self.assertTrue(server.daemon_threads)
            self.assertEqual(server.server_address[0], "127.0.0.1")
            self.assertGreater(server.server_address[1], 0)
        finally:
            server.server_close()

    def test_csv_malformed_quotes_and_row_limit(self):
        malformed_single = app.render({"checks": '"200,100'})
        self.assertIn("Check your input", malformed_single)

        malformed_mid = app.render({"checks": '200,"100\n503,200'})
        self.assertIn("Check your input", malformed_mid)

        max_rows = "\n".join(["200,100"] * 200)
        ok_200 = app.render({"checks": max_rows})
        self.assertIn("Replay summary", ok_200)
        self.assertNotIn("Check your input", ok_200)

        over_limit = "\n".join(["200,100"] * 201)
        rejected_201 = app.render({"checks": over_limit})
        self.assertIn("Check your input", rejected_201)
        self.assertIn("enter 1 to 200 complete rows", rejected_201)

    def test_python_api_invalid_types(self):
        for bad in (("200", 100), (True, 100), (200, None), (200, False), (None, "100")):
            with self.assertRaises(TypeError):
                workflows.health(*bad)
        with self.assertRaises(ValueError):
            workflows.health(200, float("nan"))

        for bad_samples in (None, "123", {"a": 1}, ["100"], [True]):
            with self.assertRaises(TypeError):
                workflows.peak(bad_samples)
        with self.assertRaises(ValueError):
            workflows.peak([float("inf")])
        self.assertEqual(workflows.peak(x for x in [10, 50, -1, 20]), 50)

        for bad_checks in (None, "TF", [1, 0], ["True"]):
            with self.assertRaises(TypeError):
                workflows.incidents(bad_checks)
            with self.assertRaises(TypeError):
                workflows.incident_timeline(bad_checks)

        with self.assertRaises(TypeError):
            workflows.health_breakdown("bad")
        with self.assertRaises(ValueError):
            workflows.health_breakdown([(200,)])

        with self.assertRaises(TypeError):
            product.status(200)
        with self.assertRaises(TypeError):
            product.evaluate(["200", "100"])
        with self.assertRaises(ValueError):
            product.evaluate({})
        with self.assertRaises(TypeError):
            inputs.parse("200,100", [product.status, int], "Recorded checks")
        with self.assertRaises(TypeError):
            inputs.whole(0)
        with self.assertRaises(TypeError):
            inputs.yesno(True)

    def test_demo_subprocess_exit_status(self):
        demo_path = Path(__file__).with_name("demo.py")
        proc = subprocess.run(
            [sys.executable, str(demo_path)],
            cwd=str(demo_path.parent),
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Processed: {'health': 2000, 'peak': 2000, 'incidents': 2000}", proc.stdout)


if __name__ == "__main__":
    unittest.main()
