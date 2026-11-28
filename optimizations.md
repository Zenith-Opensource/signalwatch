# Optimizations

## Implemented

### 1. Clear incident tracking

The incident detection logic uses simple state variables to track consecutive failures and whether an incident is already open. This avoids counting every failure in the same incident as a separate incident.

### 2. Separate health and incident logic

Health classification considers both HTTP status and latency. Incident detection considers whether the HTTP response was successful. This allows a slow successful response to be classified as slow without incorrectly opening or continuing an incident.

### 3. Incident activity

The application displays when an incident opens and when it clears. This makes the sequence of events easier to understand.

### 4. Handover report

The application provides a summary of the current incident, including its opening check, latest status, latency, and whether further investigation is required.

### 5. Existing server structure

The existing local HTTP server and generic table renderer were retained. This avoided adding unnecessary dependencies or replacing working application components.

No performance improvement measurements were collected, so no speed or memory claims are made.

## Considered but not implemented

- Persistent storage for incident history across server restarts.
- Real-time monitoring of an actual checkout service.
- Notifications when an incident opens or clears.
- More advanced dashboards and visual analytics.

These were outside the immediate evaluation scope.

## Future improvements

1. Store incident history persistently.
2. Add timestamps to checks and incident events.
3. Add filters for health status and incident history.
4. Provide downloadable incident reports.
5. Integrate with a real checkout monitoring endpoint.
6. Add automated tests specifically for incident activity and handover report edge cases.


