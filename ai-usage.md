# AI Tool Use
I used an AI assistant (Instinct, a chat-based assistant) on this evaluation.

## What it helped with
- Drafting the fixes in `workflows.py`, the incident timeline in `product.py`, the shift handover feature (`handover.py`) and the new tests.
- Drafting the first version of `approach.md`, `challenges.md` and `optimizations.md`.

## What I accepted or changed
- I accepted the 3 bugs that i found.
- I accepted the AI's three fixes and the handover design after reading them and running them myself.
- I changed the codebase after reading the AI fixes

## How the result was verified
- `python3 -m unittest discover -v`: 314 tests, 0 failures (300 supplied + 14 new).
- Ran the browser app and replayed the guide scenario by hand.
- I also made AI to compare the fixes with an independent brute-force check on random inputs.
