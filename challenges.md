# Challenges

## 1. Window Order in `peak(samples)`
- **Obstacle**: Filtering out negative latencies before slicing the last three items causes stale pre-outage values (e.g., `800` in `[800, -1, -2, -3]`) to leak into the recent peak instead of returning `None`.
- **Resolution**: Sliced `samples[-3:]` first to isolate the chronological 3-check window, then filtered `ms >= 0` within that window.

## 2. Preserving `0 ms` as a Valid Latency
- **Obstacle**: Using truthiness checks (such as `valid or None` or `ms > 0`) treats `0 ms` as invalid or empty.
- **Resolution**: Used explicit `ms >= 0` filtering and `max(valid, default=None)` so `0` is returned accurately.

## 3. Distinguishing Slow Successes from Outages in Timeline Actions
- **Obstacle**: A `200` response taking `510 ms` is classified as `"slow"`, which still counts as a successful recovery that must close an active incident without triggering a new failure streak.
- **Resolution**: Treated both `"healthy"` and `"slow"` as passing checks in `analyze_timeline()` so slow recoveries cleanly close active incidents.