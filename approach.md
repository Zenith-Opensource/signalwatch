# Approach

## Problem understood
Mira, the on-call engineer, sees checkout "healthy" while checks time out. The starter reported every non-200 as "error" and 200 as "healthy" (so timeouts, 201-299 and slow successes were wrong), took the peak over every check instead of the last three, and counted every failed check as an incident instead of a run of 2+ consecutive failures. I need correct labels, a correct recent peak and an incident timeline, plus a handover note for shift change.

## Codebase map
- `index.html` / `style.css`: page template and styling.
- `app.py`: local HTTP server. Reads the form, validates 1-200 complete CSV rows, calls `product.evaluate`, renders each returned table as HTML.
- `product.py`: parses rows (`status`, latency), builds flags (True = 2xx), calls `health`, `peak`, `incidents`, and returns the summary, handover and timeline tables.
- `workflows.py`: the three assigned functions (the bugs lived here).
- `handover.py` (new): timeline actions and the handover note.
- `demo.py` + `data.jsonl`: offline replay of 6000 rows. Tests: `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py` (supplied, unchanged).

Data flow: browser form -> `app.py` -> `product.evaluate` -> `workflows` / `handover` -> table rows -> HTML.

## Plan
1. Record baseline: 300 tests, 250 failures. Reproduce `test_health_01` (`'error' != 'healthy'`).
2. Fix `health`: None -> timeout; outside 200-299 -> error; 2xx above 500 ms -> slow; else healthy.
3. Fix `peak`: take the last three positions first, then drop negatives, then max; None if empty. Alternative considered: filter negatives first then take 3 (wrong, the guide says `[800,-1,-2,-3]` is None).
4. Fix `incidents`: a streak counter. Open on streak == 2, close on next success. I split this into `incident_events` (positions of open/close) and `incidents` (count of opens) so the timeline and the count cannot disagree.
5. Product: peak now uses only the last three checks; summary shows total incidents and whether one is currently open; timeline gets an "Incident action" column (First failure, Open incident N, Incident N continues, Close incident N).
6. Original feature: shift handover note (`handover.py`), shown on the page. It names the open incident, when it opened, the last check and the recent peak, and warns when one more failure would open an incident.

## Implementation summary
- Issue 1 (classify), Issue 2 (recent latency), Issue 3 (group failed checks): `workflows.py`.
- Browser acceptance (open/recover actions, total and open status): `product.py`, `handover.timeline_actions`.
- Feature: `handover.py`, rendered through `product.py`.
- Tests: `test_signalwatch_workflows.py`, `test_signalwatch_handover.py`.

## Verification
- `python3 -m unittest discover -v`: before 300 run / 250 failures; after 314 run / 0 failures (300 supplied + 14 new).
- Required scenario `503,140 / timeout,-1 / 200,510 / 503,180 / 503,160`: Total incidents 2, currently open since check 5, recent peak 510 ms, actions: First failure, Open incident 1, Close incident 1, First failure, Open incident 2.
- Changing check 5 to `200,160`: 1 incident, none open, closed at check 3, handover warns nothing (last check healthy).
- Edge: `200,10 / 503,10` gives no incident and the handover says one more failure opens one. Invalid input (`abc,1`) and empty input show a "Check your input" message.
- Also compared `incidents` and `peak` against an independent regex/brute-force check on 20,000 random inputs (a throwaway script, not committed).
