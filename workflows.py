def health(status, latency, slow_threshold=500):
    """Classify a single endpoint check as timeout, error, slow, or healthy."""
    if status is None:
        return "timeout"
    if status < 200 or status > 299:
        return "error"
    if latency > slow_threshold:
        return "slow"
    return "healthy"


def peak(samples):
    """Return the maximum non-negative latency among the last three checks, or None."""
    return max((value for value in samples[-3:] if value >= 0), default=None)


def analyze_incidents(checks):
    """Trace incident open/recovery transitions across ordered health booleans (True = healthy)."""
    streak = 0
    current = None
    records = []
    actions = []

    for index, is_healthy in enumerate(checks, start=1):
        if not is_healthy:
            streak += 1
            if streak == 2:
                current = {
                    "id": len(records) + 1,
                    "started_at": index - 1,
                    "opened_at": index,
                    "last_failed_at": index,
                    "recovered_at": None,
                    "failed_checks": 2,
                    "status": "Open",
                }
                records.append(current)
                actions.append(f"Incident #{current['id']} opened")
            elif streak > 2 and current is not None:
                current["last_failed_at"] = index
                current["failed_checks"] += 1
                actions.append(f"Incident #{current['id']} ongoing")
            else:
                actions.append("—")
        else:
            if current is not None:
                current["recovered_at"] = index
                current["status"] = "Resolved"
                actions.append(f"Incident #{current['id']} recovered")
                current = None
            else:
                actions.append("—")
            streak = 0

    open_count = 1 if current is not None else 0
    return {
        "total_incidents": len(records),
        "open_incidents": open_count,
        "current_status": "OPEN" if open_count else "CLEAR",
        "actions": actions,
        "incidents": records,
    }


def incidents(checks):
    """Count distinct incidents (opens on 2nd consecutive False, stays open until next True)."""
    return analyze_incidents(checks)["total_incidents"]
