# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1
- What happened?
Initially, I used checks.count(False) to count incidents. However, many test cases failed because the expected incident count was different from the total number of failed checks.
- What did you try first, and what did you observe?
I initially tried counting all False values directly.
- How did you find the cause?
 I examined the failing test cases and realized that incident counting required more careful logic than simply counting failed checks.
- What change resolved it?
I modified the logic to track consecutive failed checks using a streak counter and tested the updated implementation.
- What would you do differently next time?
I would understand the expected behavior and edge cases before writing the implementation.

## Other challenges
Add a section for each significant obstacle. If you had no major blockers, explain what you checked to confirm the work was straightforward.
