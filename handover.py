"""Shift handover: a short note for the engineer taking over the pager."""
from workflows import health, peak, incident_events


def timeline_actions(flags):
    """Incident action text for each check, in input order."""
    events = {pos: action for pos, action in incident_events(flags)}
    actions, number, streak = [], 0, 0
    for pos, ok in enumerate(flags, 1):
        if ok:
            streak = 0
            actions.append(f"Close incident {number}" if events.get(pos) == "close" else "-")
        else:
            streak += 1
            if events.get(pos) == "open":
                number += 1
                actions.append(f"Open incident {number}")
            elif streak == 1:
                actions.append("First failure")
            else:
                actions.append(f"Incident {number} continues")
    return actions


def handover(checks):
    """checks: list of (status, latency). Returns a dict describing the state."""
    if not checks:
        raise ValueError("no checks to hand over")
    flags = [s is not None and 200 <= s <= 299 for s, _ in checks]
    events = incident_events(flags)
    total = sum(1 for _, a in events if a == "open")
    is_open = bool(events) and events[-1][1] == "open"
    opened_at = events[-1][0] if is_open else None
    n = len(checks)
    status, latency = checks[-1]
    last = f"check {n} ({'timeout' if status is None else status}, {latency} ms, {health(status, latency)})"
    recent = peak([ms for _, ms in checks])
    recent_text = "no valid reading" if recent is None else f"{recent} ms"
    if is_open:
        text = (f"OPEN incident {total} of {total}, opened at check {opened_at}. "
                f"Last check: {last}. Recent peak: {recent_text}. Needs attention now.")
    else:
        streak = 0
        for ok in reversed(flags):
            if ok:
                break
            streak += 1
        warn = " One more failure opens an incident." if streak == 1 else ""
        text = (f"No open incident. {total} incident(s) in this replay. "
                f"Last check: {last}. Recent peak: {recent_text}.{warn}")
    return {"total": total, "open": is_open, "opened_at": opened_at,
            "last_check": n, "peak": recent, "text": text}