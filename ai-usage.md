# AI Tool Use

AI tool used: **ChatGPT (OpenAI)**.

## What I asked for

I used ChatGPT as a learning and debugging assistant while working on the SignalWatch assignment. I asked it to:

- explain the project structure and trace how submitted browser data reaches the workflow functions;
- help me interpret the written requirements and failing tests for `health()`, `peak()`, and `incidents()`;
- ask me questions and guide me through reasoning about edge cases rather than simply giving me code;
- help identify useful regression-test cases and explain test output;
- help organize the required documentation and check that claims matched the work completed.

## What I accepted or changed

I inspected the relevant source code and tests, reasoned through the required behavior, and made the three workflow changes myself. I added six regression tests in `test_contract.py`. I used the explanations and suggestions as guidance, not as a substitute for understanding the implementation.

I did not implement the optional original feature or the browser incident-event timeline/current-open-status behavior. The documentation does not claim that these are complete.

## How I verified the result

I ran the focused tests for each workflow and then ran `python3 -m unittest discover -v`. The final run reported 306 tests and `OK`. I also launched the browser application with `python3 app.py` and inspected the local page, and ran `python3 demo.py` to check the supplied replay output.

I am responsible for the submitted code and should be able to explain the conditions, state tracking, edge cases, and test results during the evaluation. No passwords, API keys, or other private credentials were intentionally shared with the AI tool.
