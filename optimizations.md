# Optimizations

## Implemented
- **Shared single-pass incident state machine (`workflows.incident_timeline`)**: Both `workflows.incidents` and `product.evaluate` use `incident_timeline(checks)` in a single $O(n)$ forward pass instead of duplicating transition rules across the core library and the UI adapter.
- **Zero-division and empty-window guards (`workflows.health_breakdown`)**: Handles empty inputs and all-timeout inputs (`latency = -1`) safely by returning `0.0%` share/availability and `None` average latency instead of raising `ZeroDivisionError`.
- **Measured test execution**:
  - Baseline before edits: `300 tests in 0.016s` (`276 passed, 24 failed`).
  - After `workflows.py` fix: `300 tests in 0.006s` (`300 passed`).
  - After Phase 2 additions and final audit fixes: `313 tests in 0.718s` (`313 passed`).

## Considered but not implemented
- **Client-side JavaScript preset buttons or dynamic threshold controls**: Deferred to preserve SignalWatch's zero-JavaScript HTML/CSS architecture and avoid diverging from `app.py`'s `FIELDS` CSV-row parser.
- **Separate streaming iterator optimization for `incidents`**: Deferred because check batches are bounded (1–200 rows in `app.py`), and sharing `incident_timeline` keeps timeline actions and incident counting consistent with negligible memory cost.

## Future improvements
- Support a configurable slow-latency threshold (default `500` ms) per endpoint.
- Allow uploading or comparing multiple endpoints side by side and exporting incident timelines as CSV/JSON.
- Add end-to-end browser tests (e.g., Playwright) in an unsandboxed CI environment.
