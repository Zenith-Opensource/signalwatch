def health(status, latency):
    if status is None:
        return "timeout"
    if not 200 <= status <= 299:
        return "error"
    return "slow" if latency > 500 else "healthy"

def peak(samples):
    window = samples[-3:]
    valid = [s for s in window if s >= 0]
    return max(valid, default=None)

def incident_events(checks):
    events = []
    streak = 0
    is_open = False
    for position, ok in enumerate(checks, 1):
        if ok:
            if is_open:
                events.append((position, "close"))
            streak = 0
            is_open = False
        else:
            streak += 1
            if streak == 2:
                is_open = True
                events.append((position, "open"))
    return events

def incidents(checks):
    return sum(1 for _, action in incident_events(checks) if action == "open")
