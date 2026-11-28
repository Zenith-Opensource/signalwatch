# Optimizations

## Single-Pass $O(n)$ Timeline & Handover Evaluation
- **Before**: Computing health labels, incident counts, and timeline state separately risks repeated scans and inconsistent state between the summary card and the timeline table.

- **After**: `analyze_timeline()` processes the check list in a single $O(n)$ pass, computing health classifications, streak transitions, and active incident metadata together, while `peak()` inspects only a constant 3-element slice (`samples[-3:]`).

- **Trade-off**: `build_handover()` reuses `analyze_timeline()` to keep the handover logic decoupled and independently unit-testable, trading a negligible second $O(n)$ pass on max-200 UI rows for cleaner separation of concerns.

- **Future Idea**: Memoize or share the `analyze_timeline()` result directly inside `evaluate()` if input batch sizes scale beyond interactive browser limits.