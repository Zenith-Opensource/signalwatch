# Approach

## Problem understood
SignalWatch replays chronological HTTP check results (`status, latency`) for a checkout endpoint so an on-call developer can distinguish slow successful responses from timeouts/errors and see how many distinct incidents occurred.

When inspecting the codebase before editing:
- `workflows.health` and `workflows.peak` already passed all 200 of their contract tests.
- `workflows.incidents` iterated backward (`reversed(checks)`) and counted trailing `False` values until the first `True`. That caused 24 failures out of 300 tests because it missed earlier recovered incidents, counted a single trailing failure as an incident, and counted every consecutive failure in a trailing outage as a separate incident.
- `product.py` and the browser UI did not yet show per-check incident open/recovery actions, current open status, or a status breakdown summary.

## Codebase map
- `workflows.py`: Core pure logic (`health`, `peak`, `incidents`, plus `incident_timeline` and `health_breakdown`).
- `inputs.py`: Row-level CSV parsing and integer validation (`parse`, `whole`, `yesno`).
- `product.py`: Bridges parsed textarea rows from `app.py` into `workflows`, producing summary, breakdown, and timeline tables.
- `app.py`: Local `HTTPServer` serving `index.html` and `style.css`, validating 1–200 CSV rows, and escaping rendered table cells.
- `index.html` & `style.css`: Page layout, form, status/incident guide, and badge styles.
- `demo.py` & `data.jsonl`: Offline runner executing 6,000 workflow calls (`2000` each for `health`, `peak`, `incidents`).
- `test_contract.py` (60), `test_extended_contract.py` (90), `test_scale_contract.py` (150): Supplied contract test suites (kept unmodified), plus `test_regressions.py` (14 regression tests).

## Plan
1. Replace the backward-scan implementation in `workflows.incidents` with a forward single-pass state machine matching the specification: open on the second consecutive `False` (`not healthy`), stay open across consecutive failures, and close on the next `True` (`healthy`).
2. Extract `workflows.incident_timeline(checks)` so `incidents(checks)` and `product.evaluate(data)` share the exact same transition logic, exposing `"Incident opened"`, `"Incident ongoing"`, `"Incident recovered"`, `"1st failure (watching)"`, and `"-"` in the `Check timeline` table along with `Current open status` (`Open` / `Clear`) in `Replay summary`.
3. Add an original HTML/CSS + Python feature: `workflows.health_breakdown` and a `Health breakdown` table (counts, share %, 2xx availability %, and average valid latency) paired with semantic `.badge-*` status/action pills in `app.py`/`style.css` and a `Status & incident guide` panel in `index.html`.
4. Add `test_regressions.py` covering boundary cases and UI rendering, verify all tests and `demo.py`, and document the work.

## Implementation summary
- `workflows.py`: Added `incident_timeline(checks)`, `health_breakdown(checks)`, and strict type/finiteness validation across `health`, `peak`, `incident_timeline`, `incidents`, and `health_breakdown`; updated `incidents(checks)` to count `"open"` transitions from `incident_timeline(checks)`.
- `inputs.py` & `product.py`: Added input type/mapping validation in `inputs.parse`, `inputs.whole`, `inputs.yesno`, `product.status`, and `product.evaluate`; updated `evaluate(data)` to include `Total incidents`, `Current open status`, `Recent peak`, `Avg valid latency`, and `2xx availability` in `Replay summary`, added the `Health breakdown` table, and added the `Incident action` column to `Check timeline`.
- `app.py`, `index.html`, `style.css`: Added `render_cell` in `app.py` to wrap known status/action labels in escaped `<span class="badge ...">` elements, hardened HTTP routing/headers (`urlsplit`, `411`/`400`/`413` status handling, `X-Content-Type-Options: nosniff`, `Content-Security-Policy`, `Referrer-Policy`, `Cache-Control`, 10s `Handler.timeout`, explicit UTF-8, `escape(TITLE)`/`escape(PROMPT)`), added the `Status & incident guide` `<aside>` card in `index.html`, and styled `.badge-*` pills and `.legend` in `style.css`.
- `demo.py`: Specified `encoding="utf-8"` when opening `data.jsonl`.
- `test_regressions.py`: Added 13 unit/regression tests covering `health`, `peak`, `incidents`, `incident_timeline`, `health_breakdown`, `product.evaluate`, `product.status`, `inputs`, `app.render`, `app.Handler` routing/errors/security headers, malformed CSV quotes, 200-row limits, invalid Python API types, and `demo.py` subprocess execution.

## Design Specifications & Limitations

### Negative latency specification
- In `workflows.peak` and `workflows.health_breakdown`, negative latencies (such as `-1` in `timeout,-1`) represent missing/invalid latency readings: `peak` excludes them from the 3-check maximum (returning `None` if all readings in the last 3 checks are negative), and `health_breakdown` excludes them from `avg_latency`.
- In `workflows.health`, the contract specification classifies checks strictly by `status` first (`None` -> `"timeout"`, non-2xx -> `"error"`), and then `latency > 500` -> `"slow"`, else `"healthy"`.
- Consequently, `health(200, -1)` currently returns `"healthy"` and `product.evaluate` accepts negative integers as latency. Before changing `health` or `product.evaluate` to reject negative latencies on non-timeout rows, product owners must decide whether `-1` on a `2xx` check means "unmeasured latency (allowed)" or "invalid input (reject)".

### Local server security limitations (`app.py`)
- `app.py` binds exclusively to `127.0.0.1` (loopback only; never exposed to `0.0.0.0` or public interfaces) using `ThreadingHTTPServer` with `daemon_threads = True` and a 10-second socket timeout on `Handler`.
- Responses include `X-Content-Type-Options: nosniff`, `Content-Security-Policy`, `Referrer-Policy: no-referrer`, and `Cache-Control: no-store`, and all dynamic HTML is escaped via `html.escape`. `POST /` rejects mismatched `Origin` headers with `403`.
- Because SignalWatch is a stateless local classroom/development replay tool, `POST /` has no user authentication or session-based CSRF tokens and is intended solely for local `127.0.0.1` use.

## Verification
- Before edits: `python -m unittest discover -v` -> `Ran 300 tests in 0.016s — FAILED (failures=24)`.
- After `workflows.py` fix: `python -m unittest discover -v` -> `Ran 300 tests in 0.006s — OK`.
- After Phase 2 feature & final audit fixes: `python -m unittest discover -s . -p "test*.py" -v` -> `Ran 313 tests in 0.718s — OK`.
- Offline dataset check: `python demo.py` -> `Processed: {'health': 2000, 'peak': 2000, 'incidents': 2000}` with `incidents([True, False, True, False]) => 0`.
