from collections import deque
from collections.abc import Mapping



def _iter_sequence(value, name):
    if isinstance(value, (str, bytes, bytearray, Mapping)):
        raise TypeError(f"{name} must be a sequence or iterable, not {type(value).__name__}")
    try:
        return iter(value)
    except TypeError as exc:
        raise TypeError(f"{name} must be iterable") from exc


def _validate_latency(latency, name="latency"):
    if isinstance(latency, bool) or not isinstance(latency, (int, float)):
        raise TypeError(f"{name} must be a real number")
    if not math.isfinite(latency):
        raise ValueError(f"{name} must be finite")


def health(status, latency):
    if status is not None and (isinstance(status, bool) or not isinstance(status, int)):
        raise TypeError("status must be an int or None")
    _validate_latency(latency, "latency")

    if status is None:
        return "timeout"

    if status < 200 or status >= 300:
        return "error"

    if latency > 500:
        return "slow"

    return "healthy"


def peak(samples):
    recent = deque(maxlen=3)
    for value in _iter_sequence(samples, "samples"):
        _validate_latency(value, "sample latency")
        recent.append(value)

    valid = [value for value in recent if value >= 0]
    return max(valid, default=None)


def incident_timeline(checks):
    """Return per-check incident actions and whether an incident remains open."""
    consecutive_failures = 0
    in_incident = False
    actions = []

    for check in _iter_sequence(checks, "checks"):
        if not isinstance(check, bool):
            raise TypeError("each check must be a bool")
        if check:
            actions.append("recovered" if in_incident else None)
            consecutive_failures = 0
            in_incident = False
        else:
            consecutive_failures += 1
            if not in_incident and consecutive_failures >= 2:
                in_incident = True
                actions.append("open")
            elif in_incident:
                actions.append("ongoing")
            else:
                actions.append("warning")

    return actions, in_incident


def incidents(checks):
    actions, _ = incident_timeline(checks)
    return sum(1 for action in actions if action == "open")


def health_breakdown(checks):
    """Summarize status counts, 2xx availability, and average valid latency."""
    counts = {"healthy": 0, "slow": 0, "error": 0, "timeout": 0}
    valid_latencies = []

    for item in _iter_sequence(checks, "checks"):
        if isinstance(item, (str, bytes, bytearray, Mapping)):
            raise TypeError("each check entry must be a (status, latency) pair")
        try:
            status, latency = item
        except (TypeError, ValueError) as exc:
            raise ValueError("each check entry must have exactly 2 items (status, latency)") from exc

        category = health(status, latency)
        counts[category] += 1
        if latency >= 0:
            valid_latencies.append(latency)

    total = sum(counts.values())
    ok_2xx = counts["healthy"] + counts["slow"]
    availability = (ok_2xx / total * 100.0) if total else 0.0
    avg_latency = (sum(valid_latencies) / len(valid_latencies)) if valid_latencies else None

    return {
        "total": total,
        "counts": counts,
        "availability": availability,
        "avg_latency": avg_latency,
    }
import math 
def calculate_uptime(checks):
    if not checks:
        return None

    successful_checks = sum(check is True for check in checks)
    total_checks = len(checks)

    uptime = (successful_checks / total_checks) * 100

    return round(uptime, 2)