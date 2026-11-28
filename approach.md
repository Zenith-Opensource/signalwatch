# Approach

## Project: SignalWatch

### Objective
SignalWatch monitors recorded API checkout checks. The goal is to classify service health, identify latency peaks, track incidents and provide useful information to the engineer taking over a shift.

### 1. Workflow fixes

**Health classification (`health`)**
- Missing status is classified as `timeout`.
- Non-2xx responses are classified as `error`.
- A 2xx response above 500 ms is classified as `slow`.
- Other 2xx responses are classified as `healthy`.

**Recent latency (`peak`)**
- Only the last three positions are considered.
- Negative latency readings are excluded from that window.
- The highest remaining value is returned.
- If no valid value remains, the result is `None`.

**Incident counting (`incidents`)**
- A failure is represented by `False`.
- An incident opens after two consecutive failures.
- Further consecutive failures do not create additional incidents.
- A successful check resets the failure streak and closes the active incident.

### 2. Incident timeline extension

Added `incident_timeline()` to record:
- Incident number.
- Opening check number.
- Recovery check number.
- Current incident status.

This makes incident history visible instead of displaying only the total count.

### 3. Original feature: Shift Handover Report

Added `build_handover_report()` in `product.py`.

The report gives the next engineer a short summary of:
- Whether an incident is currently open.
- When the active incident started.
- The latest check's HTTP status, latency and health.
- Whether there are no active incidents or no checks recorded.

### 4. Testing

The supplied test suite and dataset were preserved.

Additional regression tests were added for the incident timeline and handover report.

Verification command:

`python3 -m unittest discover -v`

Observed result: 308 tests passed.

### 5. Design choices

The implementation uses the existing Python workflow functions and browser interface rather than introducing external dependencies.

The incident timeline is kept separate from the incident-counting function so the original workflow remains reusable.