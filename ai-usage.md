# AI Usage Disclosure

- **Tool Used**: Chat-GPT
- **How It Was Used**: Used to interpret the problem contracts in `ISSUES.md`, verify boundary conditions for `health`, `peak`, and `incidents`, structure the Shift Handover feature in `product.py`, and draft regression tests in `test_regression.py`.

- **What Was Accepted & How It Was Verified**: Reviewed every line of code against the specification and verified all changes locally by running `python3 -m unittest discover -v` (305/305 passing), `python3 demo.py` (6,000 records processed), and testing normal and edge-case inputs in the browser UI at `http://127.0.0.1:8765`.
