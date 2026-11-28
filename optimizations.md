# Optimizations

## Implemented
Peak calculation now examines at most three values after slicing, rather than scanning the full history. Incident actions, total, and current state are produced in one pass, which keeps the summary and timeline consistent. The health breakdown is a compact `Counter` over the already-classified results. No performance benchmark was collected.

## Considered but not implemented
Persisting incidents with timestamps was not added because the input has ordered checks but no timestamps or storage requirement.

## Future improvements
Add timestamps, alert acknowledgements, endpoint filters, and a trend chart once real monitoring data is available.
