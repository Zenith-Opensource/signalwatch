# Optimizations

## Implemented
- Reliability and clarity: one function (`incident_events`) produces the open/close positions, and both the count and the timeline use it, so the total and the timeline cannot disagree.
- `incidents` reads each check once (single pass, O(n) time, O(1) extra state besides the event list). I did not time it, so I make no speed claim.
- `peak` only looks at the last three items instead of scanning every latency (before: `max` over all samples; after: at most 3 values). This is a correctness fix; no timing measured.

## Considered but not implemented
- Persisting checks or loading from a file: out of scope for a local classroom replay.
- A chart of latency: more code than the on-call decision needs.

## Future improvements
- Let the engineer pick the slow threshold (500 ms) and streak length (2) in the UI.
- Compare two monitoring periods side by side.
- Time the report on large replays and measure before claiming a speed-up.
