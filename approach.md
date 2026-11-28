# Approach

## Problem understood
SignalWatch must separate a transport outage from a successful but slow checkout call. It must also report the highest usable latency from only the latest three checks and turn repeated failed checks into one incident until checkout recovers.

## Codebase map
- `app.py` accepts the form, parses its CSV rows, calls `product.evaluate`, then renders its returned tables.
- `product.py` converts statuses, invokes `workflows.py`, and supplies the summary, health breakdown, and timeline rows.
- `workflows.py` owns health classification, latency selection, and incident state.
- `demo.py` reads the JSONL replay data and invokes each workflow directly.

## Plan
Classify `None` before HTTP ranges, accept every 2xx success, and apply the slow threshold only afterwards. Slice the latency sequence before discarding negatives so old readings cannot affect the report. Use one small state machine for incident actions, the count, and the final open state; that prevents the timeline and summary from disagreeing.

## Implementation summary
- `workflows.py`: implemented the three assigned workflow contracts and added `incident_events` for open/recovery actions.
- `product.py`: added the incident action column, incident status, and the original health-breakdown feature so on-call staff can see the mix of healthy, slow, error, and timeout checks.
- `test_regressions.py`: added boundary and rendered-product regression coverage.

## Verification
`python3 -m unittest -v` was attempted first, but this Windows machine exposes Python as `py -3` rather than `python3`. `py -3 -m unittest -v` passed all 303 tests. `py -3 demo.py` replayed the supplied health, peak, and incident inputs; the corrected examples include `health(None, 501) => timeout`, `peak([999, 0, -1, 2]) => 2`, and `incidents([True, False, False, True]) => 1`.

Normal replay input: `503,140 / timeout,-1 / 200,510 / 503,180 / 503,160`. Expected and observed: 2 incidents, Open status, 510 ms recent peak, incident opens on checks 2 and 5, and recovery on check 3.

Boundary replay input: `200,500 / 503,80 / timeout,-1 / 200,40`. Expected and observed: 1 incident, No open incident, 80 ms recent peak (the first 500 ms result is outside the final three checks), opening on check 3, recovery on check 4.
