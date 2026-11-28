def health(status, latency):
    """Classify one checkout check without treating slow successes as outages."""
    if status is None:
        return "timeout"
    if not 200 <= status < 300:
        return "error"
    return "slow" if latency > 500 else "healthy"

def peak(samples):
    """Return the highest non-negative latency from the latest three checks."""
    valid = [latency for latency in samples[-3:] if latency >= 0]
    return max(valid, default=None)

def incidents(checks):
    return incident_events(checks)[1]


def incident_events(checks):
    """Return timeline actions, incident total, and whether an incident remains open."""
    actions = []
    total = 0
    consecutive_failures = 0
    is_open = False

    for healthy in checks:
        if healthy:
            actions.append("Recovered" if is_open else "—")
            consecutive_failures = 0
            is_open = False
        else:
            consecutive_failures += 1
            if not is_open and consecutive_failures == 2:
                total += 1
                is_open = True
                actions.append("Incident opened")
            else:
                actions.append("—")

    return actions, total, is_open
