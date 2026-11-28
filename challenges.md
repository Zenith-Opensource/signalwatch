# Challenges

This file records the actual debugging work and limitations encountered during the assignment.

## Challenge 1 — Health classification

- **What happened?** The original `health()` implementation returned `healthy` only for status `200` and returned `error` for every other status. It did not handle a missing status as a timeout, other successful 2xx codes, or the slow-latency threshold.
- **What did you try first, and what did you observe?** I inspected the function and compared its behavior with the issue requirements and failing contract tests. The exact-200 check could not satisfy cases such as status `201` or `204`.
- **How did you find the cause?** The condition checked one exact status code rather than the full successful 2xx range, and it did not consider latency or `None`.
- **What change resolved it?** I added an explicit timeout check, classified status codes from 200 through 299 as successful, and used the 500 ms boundary to distinguish `healthy` from `slow`. Non-2xx statuses return `error`.
- **What would you do differently next time?** I would write down the decision table and boundary cases before editing, then test each branch as soon as the function is changed.

## Challenge 2 — Recent peak latency

- **What happened?** The original `peak()` returned the maximum value from the entire input, including readings older than the latest three checks and negative values that represent invalid readings.
- **What did you try first, and what did you observe?** I checked the failing examples and compared the returned maximum with the required recent three-check window. A large old reading could incorrectly win even when it was outside the window.
- **How did you find the cause?** The implementation applied `max()` directly to the complete list without first selecting the recent window or filtering invalid readings.
- **What change resolved it?** I selected `samples[-3:]`, retained only values greater than or equal to zero, and returned `max(..., default=None)` so an empty valid window returns `None`.
- **What would you do differently next time?** I would test the window boundary separately from the invalid-value rule, including inputs shorter than three values and a valid zero.

## Challenge 3 — Consecutive incident grouping

- **What happened?** The original `incidents()` counted every `False` value. That counted repeated failures in one continuous streak as multiple incidents.
- **What did you try first, and what did you observe?** I traced the required sequence of failures and recoveries. The key behavior was that a successful check resets the consecutive-failure streak, while a long uninterrupted streak must count only once.
- **How did you find the cause?** Counting `False` values does not track sequence state or identify when the second consecutive failure occurs.
- **What change resolved it?** I used a counter for the current consecutive failure streak. When it reaches two, the incident total increases once; subsequent failures do not increase it again. A successful check resets the streak to zero.
- **What would you do differently next time?** I would trace a short sequence by hand before coding, including failure-failure-failure, failure-success-failure-failure, and an empty sequence.

## Other challenges

The project was new to me, so I first had to understand how the browser, input parser, product layer, workflow functions, and tests fit together. I inspected `app.py`, `product.py`, `inputs.py`, `workflows.py`, the demo, and the test files before making changes. I used the focused tests after each fix and then ran the complete suite to check for regressions.

The browser starter could be launched and inspected, but I did not implement the original feature or the incident-event timeline/current-open-status behavior. I therefore do not claim that the browser feature requirements are complete.
