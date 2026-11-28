# Approach

## Problem understood
An on-call engineer needs to know if checkout is fine or if something is actually down. The starter code was labeling checks wrong, taking the peak from the full history and counting every single failure as an incident, so the page was showing wrong info.

## Codebase map
I looked at index.html, app.py, product.py, inputs.py and workflows.py. The form in index.html posts to app.py. render() parses the textarea into rows, then evaluate() in product.py calls parse() from inputs.py to make (status, latency) pairs. After that it calls health(), peak() and incidents() from workflows.py, and the results go back to app.py which builds the html tables. All 3 bugs were in workflows.py.

## Plan
First I ran the tests and checked which ones fail. Then I fixed one function at a time, health, then peak, then incidents, and reran the tests after each fix. I thought about rewriting everything but the functions were small, so fixing the conditions inside was cleaner and no other file had to change.

## Implementation summary
All changes are in workflows.py, in the commit "solved all the 3 bugs" on branch evaluation/shalok1212 (PR #7). health() now handles None, the full 2xx range and the 500ms rule. peak() slices the last 3 readings and drops the negatives. incidents() uses a streak counter and only counts groups of 2 or more failures.

## Verification
python3 -m unittest discover -v went from 50 pass / 250 fail to Ran 300 tests, OK. I also checked tricky cases by hand: exactly 500ms, all negative last 3, empty list, and a failure streak at the end. Also ran the app and clicked Run example to see slow actually showing in the Health column.
