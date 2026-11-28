# Challenges

## Project: SignalWatch

### 1. Health classification boundaries

The health workflow needed to distinguish slow successful responses from actual failures.

A response taking exactly 500 ms must remain healthy. Only a response above 500 ms is slow.

The classification logic was updated to follow this boundary.

### 2. Recent latency window

A key edge case was the difference between selecting the last three positions and selecting the last three valid readings.

The implementation selects the last three positions first and then removes negative readings.

This prevents older readings outside the required window from affecting the result.

### 3. Consecutive failure handling

An isolated failure must not create an incident.

The incident logic therefore tracks consecutive failures and opens an incident only when the second consecutive failure occurs.

A successful check resets the failure streak.

### 4. Incident recovery tracking

The original incident count did not provide a detailed record of when incidents opened and recovered.

An additional incident timeline was implemented to store opening and recovery check numbers.

### 5. Empty input handling

The handover report needs to handle an empty sequence without attempting to access a nonexistent latest check.

An explicit empty-input response was added and covered by a regression test.

### 6. Verification

The supplied tests and additional regression tests were run using:

`python3 -m unittest discover -v`

Observed result: 308 tests passed.
