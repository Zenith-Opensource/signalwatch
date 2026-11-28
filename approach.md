# Approach

## Root Causes & Fixes (`workflows.py`)
1. **`health(status, latency)`**: Replaced the `status == 200` check with explicit handling for `status is None` (`"timeout"`), full 2xx validation `200 <= status <= 299` (`"error"` otherwise), and strict threshold `latency > 500` (`"slow"` vs `"healthy"`).

2. **`peak(samples)`**: Sliced the last three positions first (`samples[-3:]`) before filtering non-negative latencies (`ms >= 0`), returning `max(valid, default=None)` so `0` is preserved and empty valid windows return `None`.

3. **`incidents(checks)`**: Tracked consecutive failures (`streak`). An incident opens and increments the total count only when `streak == 2`, stays open across longer streaks, and resets `streak = 0` on any healthy check.

## Timeline & Original Feature (`product.py`)
- Added `analyze_timeline()` to annotate every check with its lifecycle action (`First failure`, `Open incident N`, `Close incident N`, `Recovered (isolated failure)`) and display whether an incident is currently open.
- Added `build_handover()` (**Shift handover brief**) so an incoming on-call engineer immediately sees whether to escalate, which incident is active, the last check status/latency, and the 3-check valid peak.

## Verification
- Ran `python3 -m unittest discover -v`: all 300 supplied tests plus 5 new tests in `test_regression.py` pass (`305 OK`).