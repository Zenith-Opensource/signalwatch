# Optimizations

## Implemented
- **Single-pass shared incident analysis (`workflows.py`)**: `analyze_incidents` computes total incidents, open incident status, per-check open/ongoing/recovery actions, and incident records in a single $O(N)$ pass, and `incidents(checks)` reuses it without duplicating state-machine logic. The full 311-test suite runs in `0.009s`.
- **Single-pass `peak` comprehension (`workflows.py`)**: Sliced only the trailing 3 elements (`samples[-3:]`) with a generator expression (`max((v for v in samples[-3:] if v >= 0), default=None)`), avoiding extra list allocations.
- **Zero-JS interactive replay controls (`app.py`, `style.css`)**: Implemented scenario presets, slow-threshold configuration, timeline filtering, and inline CSS latency bars using standard HTML form controls and pure CSS, keeping page weight minimal and behavior deterministic.

## Considered but not implemented
- **Client-side JavaScript chart rendering**: Considered rendering an interactive `<canvas>` or SVG chart in JS, but kept the Signal Strip and latency bars in pure HTML/CSS + Python to honor the HTML/CSS + Python scope and avoid extra script complexity.

## Future improvements
- **Endpoint grouping & timestamps**: Support multiple named endpoints and ISO timestamps in CSV inputs to compute real-time MTTR in seconds rather than check counts.
- **CSV / JSON incident report export**: Add a download endpoint (`GET /export`) to export the Incident Ledger for post-incident reviews.
