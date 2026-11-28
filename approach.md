# Approach

## Problem understood
SignalWatch tracks recorded HTTP health checks for campus checkout so an on-call developer can tell a slow successful `2xx` response apart from an outage, inspect recent valid latency, and see how many distinct incidents occurred (and whether an incident is currently open).

Three core workflows in `workflows.py` needed to enforce the issue specifications, and the browser app needed incident open/recovery timeline actions, total and current open status visibility, regression coverage, and an original HTML/CSS + Python feature:
1. **Issue 1 (`health`)**: Missing status (`None`) → `"timeout"`; non-`2xx` status → `"error"`; `2xx` over `500` ms → `"slow"`; other `2xx` → `"healthy"`.
2. **Issue 2 (`peak`)**: Maximum non-negative latency across the last three checks in chronological order, returning `None` when none of the last three readings are valid.
3. **Issue 3 (`incidents`)**: Count distinct outages on ordered booleans (`True` = healthy), opening on the second consecutive failure and staying open until the next healthy check.
4. **Browser acceptance & original feature**: Show incident open/recovery actions per check in the timeline, surface total and current open incident status, and build an **On-Call Triage & SLO Replay Studio**.

## Codebase map
- `workflows.py`: Pure functions `health`, `peak`, `incidents`, and `analyze_incidents` (shared single-pass state machine tracking open/ongoing/recovered actions and structured incident records).
- `inputs.py`: CSV row parsing and validation helpers (`parse`, `whole`, `yesno`).
- `product.py`: Replay orchestration (`analyze_replay`, `evaluate`), preset definitions (`PRESETS`), slow-threshold validation (`parse_threshold`), and triage verdict generation (`_build_triage`).
- `app.py`, `index.html`, `style.css`: Standard-library `http.server` UI rendering the KPI summary cards, chronological Signal Strip, Check Timeline with inline latency bars, Incident Ledger, custom slow-threshold/filter controls, and quick scenario presets.
- `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`: Supplied 300 contract tests (kept intact).
- `test_regressions.py`: Added 11 regression and feature tests covering normal and boundary cases.

## Plan
1. Consolidate `incidents` and per-check open/recovery transition tracking into `analyze_incidents` in `workflows.py` so both CLI tests and the browser timeline share one state machine.
2. Extend `product.py` with `analyze_replay` (returning total/open counts, per-check actions, latency bar percentages, SLO metrics, and plain-English triage advice) while keeping `evaluate` backwards-compatible.
3. Upgrade `app.py`, `index.html`, and `style.css` with the On-Call Triage & SLO Replay Studio (zero external dependencies, pure HTML/CSS + Python, full HTML escaping).
4. Add `test_regressions.py` and verify all tests, `demo.py`, and live HTTP `GET`/`POST` responses.

## Implementation summary
- `workflows.py`: Added optional `slow_threshold=500` to `health`, concise `peak` generator comprehension, and `analyze_incidents` powering `incidents`.
- `product.py`: Implemented `PRESETS`, `FILTER_MODES`, `parse_threshold`, `_build_triage`, `analyze_replay`, and updated `evaluate`.
- `app.py`, `index.html`, `style.css`: Added preset buttons, slow-threshold and filter controls, 4 KPI cards, chronological Signal Strip, inline CSS latency bars in Check Timeline, and Incident Ledger table.
- `test_regressions.py`: Added 11 tests across `WorkflowBoundaryRegressionTests`, `IncidentTimelineTests`, and `TriageStudioFeatureTests`.

## Verification
- `python -m unittest discover -q` (and `-v`): **311 tests passed** (300 supplied contract tests + 11 regression/feature tests).
- `python demo.py`: Processed `{'health': 2000, 'peak': 2000, 'incidents': 2000}`.
- Browser server smoke test (`python app.py --port 8769`): Verified HTTP `200` on `GET /`, `GET /style.css`, and `POST /` with open/recovery actions and `CLEAR (0 open)` status rendered.
