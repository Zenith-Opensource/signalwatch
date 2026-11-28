# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1: Misleading scale-test passes in `incidents`
- **What happened?** Out of 300 supplied tests, 24 `incidents` tests failed while all 50 `incidents_scale_*` tests in `test_scale_contract.py` passed.
- **What did you try first, and what did you observe?** Inspecting the test runner output showed failures only in `test_contract.py` (12) and `test_extended_contract.py` (12), while `test_scale_contract.py` reported 150/150 passing.
- **How did you find the cause?** Reading `test_scale_contract.py` revealed that `scenarios(i)` generated `[True] * (i + 1)` for `i < 5` (expected `0`) and ended with `[True, False, False]` for `i >= 5` (expected `2`). Because the buggy `workflows.incidents` counted trailing `False`s from the end, it accidentally returned `0` and `2` for those exact shapes while failing on recovered incidents (`[False, False, True]`) or longer outages (`[False, False, False]`).
- **What change resolved it?** Replaced the backward loop with a forward state machine in `workflows.incident_timeline` that tracks `consecutive_failures` and `in_incident`, and made `incidents` count `"open"` events.
- **What would you do differently next time?** Read test generators alongside failure traces so coincidental passes in generated suites do not obscure the underlying state-machine bug.

## Challenge 2: Extending the UI without breaking `app.py`'s CSV form contract
- **What happened?** `app.py` expects every entry in `product.FIELDS` to be a `<textarea>` containing 1 to 200 CSV rows and escapes all table cell text via `html.escape`.
- **What did you try first, and what did you observe?** Adding a scalar configuration field (like a threshold input) directly to `product.FIELDS` would have rendered an awkward multi-line CSV `<textarea>` and required changing `app.py`'s validation loop.
- **How did you find the cause?** Reviewing `app.py` (`render`) showed that `product.evaluate` returns generic `(title, headers, rows)` tuples, and `app.py` renders them uniformly into HTML tables.
- **What change resolved it?** Built the `Health breakdown` table inside `product.evaluate` using the existing table contract, added allowlisted, HTML-escaped `<span class="badge ...">` rendering in `app.py` (`render_cell`), and added the `Status & incident guide` in `index.html` + `style.css` without altering `app.py`'s input parsing contract.
- **What would you do differently next time?** Inspect the server's form/validation loop before designing UI inputs so enhancements fit cleanly into existing extension points.

## Challenge 3: Local socket restriction during automated browser verification
- **What happened?** Attempting to bind and connect to `HTTPServer(('127.0.0.1', 0), app.Handler)` inside the automated terminal environment raised `PermissionError: [WinError 10013]`.
- **How did you verify?** Verified `app.render({})`, `app.render` error handling, and `app.Handler` GET/POST routing directly in Python against in-memory streams, and kept `app.py` runnable directly from a local user terminal (`py -3 app.py`).
