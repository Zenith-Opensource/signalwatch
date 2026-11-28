# Approach

## Problem understood

SignalWatch monitors campus checkout checks and helps identify when the checkout service needs attention.

The main problems were in the health classification, recent peak calculation, and incident detection logic. The application needed to correctly identify timeouts, HTTP errors, slow successful responses, and consecutive failures.

An incident should open only after two consecutive failed checks. A successful response should clear an open incident, including a slow successful response.

## Codebase map

Files inspected:

- `workflows.py` – contains the core `health`, `peak`, and `incidents` functions.
- `product.py` – parses recorded checks, calls the workflow functions, and prepares the replay summary and timeline.
- `inputs.py` – handles input parsing.
- `app.py` – runs the local HTTP server, accepts browser input, calls `evaluate()`, and renders the returned sections as HTML tables.
- `index.html` – provides the application page structure.
- `style.css` – contains the page styling.
- `test_contract.py`, `test_extended_contract.py`, and `test_scale_contract.py` – contain the supplied automated tests.

Data flow:

1. The user enters checkout checks in the browser.
2. `app.py` receives the submitted input.
3. The input is parsed and validated.
4. `product.py` calls the workflow functions.
5. The results are returned as sections and rows.
6. `app.py` renders the results in the browser.

## Plan

1. Understand the expected behavior from the assignment guide.
2. Inspect the existing workflow functions and supplied tests.
3. Correct health classification, recent peak calculation, and incident detection.
4. Connect the workflow results to the product interface.
5. Add incident activity and an incident handover report.
6. Verify the behavior using automated tests and a browser replay.

I kept the existing application structure rather than replacing the server or introducing additional libraries. This reduced unnecessary changes and helped preserve compatibility with the supplied tests.

## Implementation summary

- `workflows.py`: corrected the core workflow behavior.
- `product.py`: connects parsed checks to the workflow functions and prepares the replay summary, check timeline, incident activity, and handover report.
- `app.py`: uses the returned sections to display the results in the browser.

The implementation also provides a handover summary showing when the current incident opened, its current state, and the latest check details.

GitHub issue, commit, and PR references: add the actual links after creating them.

## Verification

Commands executed:

```powershell
py -3 -m unittest discover -v
py -3 app.py
```

Observed results:

- All 300 tests passed.
- The local application started successfully at `http://127.0.0.1:8765`.
- The browser displayed the Replay Summary, Check Timeline, Incident Activity, and Handover Report.

Sample scenario:

```text
503,140
timeout,-1
200,510
503,180
503,160
```

Observed results:

- Total incidents: 2
- Recent peak: 510 ms
- Incident opened at check 2.
- Incident cleared at check 3.
- A second incident opened at check 5 and remained open.

