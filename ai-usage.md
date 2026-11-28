# AI Tool Use

AI assistance (**Gemini 4 Hydrogen**) was used for codebase analysis, root-cause diagnosis, implementation, regression test authoring, and documentation drafting.

- **Analysis & diagnosis**:
  - *Asked for*: Full inspection of all Python modules, supplied test files (`test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`), and documentation, plus root-cause identification for all failing tests without modifying existing test files.
  - *Accepted & verified*: Confirmed all 24 failures were in `workflows.incidents` due to its backward-scanning logic. Verified by running `python -m unittest discover -v` before and after fixing `workflows.py` (`24 failures` -> `300/300 ok`).
- **Feature implementation & regression tests**:
  - *Asked for*: Adding incident open/recovery timeline actions, total and current open status, an original HTML/CSS + Python feature (`Health breakdown`, `2xx availability`, `Avg valid latency`, status badges, and status/incident guide), and `test_regressions.py`.
  - *Accepted & verified*: Reviewed all edits in `workflows.py`, `inputs.py`, `product.py`, `app.py`, `demo.py`, `index.html`, `style.css`, and `test_regressions.py`; verified with `python -m unittest discover -s . -p "test*.py" -v` (`313/313 ok`).
- **Documentation**:
  - *Asked for*: Completing `approach.md`, `challenges.md`, `optimizations.md`, and `ai-usage.md` with observed commands and counts.
  - *Accepted & verified*: Cross-checked all file paths, symbol names, and command outputs against observed terminal runs.
