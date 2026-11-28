# Challenges

## Challenge 1: Keeping `incidents()` and timeline open/recovery state aligned
- **What happened?** A previous draft (`handover_report`) in `workflows.py` used `True` to represent a *failed* check, whereas `incidents(checks)` and `test_contract.py` define `True` as *healthy*.
- **What did you try first, and what did you observe?** Inspecting `product.py` showed `flags = [s is not None and 200 <= s < 300 for s, _ in checks]`, which sets `True` for `2xx` healthy/slow checks and `False` for errors/timeouts. Passing `flags` directly into a `True = failed` helper would have inverted every outage.
- **How did you find the cause?** By comparing `ISSUES.md`, `product.py`, and `workflows.py` side by side before wiring the timeline into the UI.
- **What change resolved it?** Replaced the mismatched draft with `analyze_incidents(checks)` using the same `True = healthy` contract, and made `incidents(checks)` return `analyze_incidents(checks)["total_incidents"]` so both share one state machine.
- **What would you do differently next time?** Standardize boolean polarity in a docstring and write a shared contract test before adding secondary helpers.

## Challenge 2: Distinguishing slow `2xx` responses from outages in the UI
- **What happened?** A `200` response taking `510 ms` is classified as `"slow"` by `health()`, yet it still recovers an open outage (`200 <= s < 300` is `True`).
- **What did you try first, and what did you observe?** Showing only incident counts hid whether a `"CLEAR"` status still had degraded latency.
- **How did you find the cause?** Tracing the default replay (`503,140`, `timeout,-1`, `200,510`, `503,180`, `503,160`) showed Check #3 (`200, 510`) both closed Incident #1 and exceeded the `500 ms` threshold.
- **What change resolved it?** Added explicit `"ALL CLEAR · Slow 2xx Degradation"` triage states, slow-check counts, and a Signal Strip + Check Timeline showing both the `"slow"` health badge and `"Incident #1 recovered"` action together.
- **What would you do differently next time?** Model availability (`2xx` vs failure) and latency SLOs (`<= threshold` vs `> threshold`) as separate, clearly labeled UI indicators from the start.
