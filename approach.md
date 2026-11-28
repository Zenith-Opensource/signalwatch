# Approach

## 1. Problem Understood

The problem was to improve the reliability of SignalWatch's monitoring workflows.

The project required fixing three issues:

- Correctly classifying service health using HTTP status codes and response latency.
- Finding the highest valid value among the last three samples.
- Counting incidents only after two consecutive failed checks.

I also developed an original feature called **Incident Handover Report**, which provides a summary of incidents to help another person understand the current monitoring situation.

## 2. Codebase Map

Relevant project files:

- `workflows.py`: Contains the health, peak, incidents and handover report functions.
- `test_contract.py`: Contains the original contract tests.
- `test_extended_contract.py`: Contains additional workflow tests.
- `test_scale_contract.py`: Contains scale-related tests.
- `test_handover.py`: Contains regression tests for my original feature.
- `app.py`, `product.py`, `index.html` and `style.css`: Application and interface files.

## 3. Plan

I followed these steps:

1. Inspected the existing workflow functions and project tests.
2. Understood the expected behaviour of each function.
3. Fixed the three workflow issues individually.
4. Ran the supplied tests to verify the fixes.
5. Designed and implemented the Incident Handover Report as a separate function.
6. Added dedicated regression tests for the new feature.
7. Ran the complete test suite again.

I kept the existing `incidents()` function unchanged while implementing the handover report separately.

## 4. Implementation Summary

### Fix 1: Health Function

Updated `health()` to handle:
- Missing status codes as timeouts.
- Non-2xx status codes as errors.
- Successful responses with latency above 500 ms as slow.
- Other successful responses as healthy.

### Fix 2: Peak Function

Updated `peak()` to:
- Consider only the last three samples.
- Ignore negative values.
- Accept zero as a valid value.
- Return `None` if no valid samples remain.

### Fix 3: Incidents Function

Updated `incidents()` to count an incident only when two consecutive checks fail. Further consecutive failures belong to the same incident, and a successful check resets the failure streak.

### Original Feature: Incident Handover Report

Added `handover_report()` to provide:
- Total incident count.
- Opening check number of each incident.
- Clearing check number, if cleared.
- Current incident status.
- Result of the latest check.

The function also handles empty input and isolated failures.

## 5. Verification

Manual testing:
- Tested multiple incidents.
- Tested sequences with no incidents.
- Tested continuous failures.
- Tested empty input.

Regression testing:
- Added five tests in `test_handover.py`.

Final verification command:

`py -3 -m unittest discover -v`

Observed result:

`Ran 305 tests ... OK`

All 305 tests passed.

### Browser Verification

I integrated `handover_report()` into `product.py` and connected its output to the browser dashboard.

I tested two scenarios:

1. Open incident: two incidents, with the second remaining open.
2. Cleared incident: one incident opened at check 3 and cleared at check 4.

Both scenarios displayed the expected handover status and last-check result.