# Approach

## Problem understood

SignalWatch helps an on-call engineer interpret recorded service checks. The assigned defects were in the three workflow functions in `workflows.py`:

1. **Health classification:** distinguish a missing HTTP status (timeout), a non-2xx response (error), a successful 2xx response above 500 ms (slow), and other 2xx responses (healthy).
2. **Recent latency:** consider the last three recorded positions in input order, discard negative values from that window, and return the largest remaining value or `None` when no valid value remains.
3. **Incident grouping:** treat `True` as healthy and `False` as failed. An incident opens on the second consecutive failure, is counted once, and remains open until a successful check resets the failure streak.

The key distinction was to count incidents, not individual failed checks. Similarly, the latency window is based on the last three positions, not the last three non-negative values.

## Codebase map

- `workflows.py` contains `health`, `peak`, and `incidents`, the three functions changed for the assigned issues.
- `test_contract.py` calls those functions directly and contains the contract tests, including the six additional regression tests added for this work.
- `test_extended_contract.py` and `test_scale_contract.py` provide additional and scale-oriented workflow cases.
- `data.jsonl` contains recorded workflow examples. `demo.py` reads each JSONL record, calls the selected function in `workflows.py`, and prints example results and processed counts.
- For the browser path, `app.py` receives form submissions and renders tables; `product.py` parses the recorded checks and calls the workflow functions; `inputs.py` validates and converts input; `index.html` and `style.css` provide the page structure and styling.

## Plan

1. Read `ISSUES.md` and the workflow rules in the student guide before changing code.
2. Run the starter demo and the complete test suite to capture the original behavior. The starter baseline was 300 tests, with 250 failures and 50 passes.
3. Fix one workflow at a time, using a targeted test before running the broader suite.
4. Add a small regression test for a boundary or edge case for each workflow.
5. Run the complete test suite and inspect the Git diff before committing each focused change.

For latency, I selected the last three positions first (`samples[-3:]`) and only then filtered out negative values. For incidents, I used a consecutive-failure counter and incremented the incident total only when that counter reached exactly two. This avoids counting every later failure in the same incident as a new incident.

## Implementation summary

### Health classification — `workflows.py`

- Return `"timeout"` when `status is None`.
- Treat the inclusive HTTP status range 200–299 as successful.
- For a successful response, return `"slow"` only when latency is greater than 500 ms; otherwise return `"healthy"`.
- Return `"error"` for statuses outside the 2xx range.
- Added `test_health_20` for status 299 and `test_health_21` for status 300.
- Local commit: `9e9295d` — `Fix health classification and add boundary regression tests`.

### Recent peak latency — `workflows.py`

- Slice the last three input positions before filtering.
- Keep values greater than or equal to zero, so zero remains valid.
- Return `max(valid_samples, default=None)`.
- Added `test_peak_20` for a zero-only valid value in the last-three window and `test_peak_21` to prove that an older value outside the window is ignored.
- Local commit: `bde1400` — `Fix recent peak latency and add regression tests`.

### Incident grouping — `workflows.py`

- Track the current consecutive-failure count and the number of incidents.
- Increment the incident total exactly when the failure count reaches two.
- Reset the consecutive-failure count on a healthy check.
- Added `test_incidents_20` for a long uninterrupted failure streak and `test_incidents_21` for empty input.
- Local commit: `0635d6f` — `Fix incident grouping and add regression tests`.

All three commits were created locally on branch `evaluation/sachin-h-muhal`. At the time this document was prepared, the commits had not yet been pushed and no pull request had been submitted.

## Verification

Commands run and observed results:

- `python3 demo.py` — completed and printed the sample workflow outputs and `Processed: {'health': 2000, 'peak': 2000, 'incidents': 2000}`. The original demo output exposed the incorrect starter behavior before the fixes.
- Targeted health tests — 22 tests passed, including the two added boundary tests.
- Targeted peak tests — tests `test_peak_00` through `test_peak_21` passed.
- Targeted incident tests — the 20 original incident contract tests and the two added regression tests passed.
- `python3 -m unittest discover -v` — **306 tests ran and the suite finished with `OK`** (0 failures).
- `git diff --check` — no output after cleanup, indicating no whitespace errors in the checked changes.
- `git status` after each commit — `working tree clean`.

## Scope not completed

The three assigned workflow defects and their regression tests are complete. The browser application was launched locally and its existing summary/check table was viewed. However, the additional browser requirement to show incident-open and recovery actions in the timeline and the current open/closed incident state was not implemented in this work. The optional original feature (for example, an incident handover summary) was also not implemented. These are not claimed as completed deliverables.
