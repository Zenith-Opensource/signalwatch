# Challenges

## Challenge 1: Understanding Incident Detection Logic

- **What happened?** I needed to understand how consecutive failures should be counted as a single incident rather than counting every failed check separately.
- **What did I try first?** I examined the existing `incidents()` function and worked through different sequences of passed and failed checks.
- **How did I find the cause?** I understood that an incident should open only after the second consecutive failure.
- **What change resolved it?** I used a counter to track consecutive failures and reset it whenever a check passed.
- **What would I do differently next time?** I would create small test examples before implementing the complete logic.

## Challenge 2: Understanding Check Numbering

- **What happened?** I needed to record the exact check number at which an incident opened or cleared.
- **What did I try first?** I explored how Python loops provide values from a list.
- **How did I find the cause?** I learned how the built-in `enumerate()` function provides both the position and value of each element.
- **What change resolved it?** I used `enumerate(checks, start=1)` to track check numbers starting from 1.

## Challenge 3: Designing the Incident Handover Report

- **What happened?** The existing `incidents()` function returned only the total number of incidents. The new feature needed to provide additional information.
- **How did I approach it?** I designed a separate `handover_report()` function that stores incident opening and clearing information.
- **What change resolved it?** I used a list of dictionaries to store incident details and tracked the currently open incident separately.
- **What did I learn?** Separating the new reporting functionality from the existing incident-counting function helps keep the implementation organised.

## Verification and Testing

I tested the new feature with multiple incidents, no incidents, continuous failures, isolated failures and empty input.

I also created five regression tests in `test_handover.py`.

Finally, I ran the complete test suite and verified that all 305 tests passed.