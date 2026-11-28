from workflows import analyze_incidents, health, peak
from inputs import parse

TITLE = "SignalWatch"
PROMPT = "Replay campus checkout checks, trace incident open/recovery events, and triage SLO health."
FIELDS = [
    (
        "checks",
        "Recorded checkout checks",
        "HTTP status (100–599 or timeout), latency in milliseconds. Enter the oldest check first.",
        "503,140\ntimeout,-1\n200,510\n503,180\n503,160",
    )
]

PRESETS = {
    "default": (
        "Default Replay",
        "503,140\ntimeout,-1\n200,510\n503,180\n503,160",
        500,
    ),
    "flapping": (
        "Flapping (0 Incidents)",
        "503,120\n200,110\ntimeout,-1\n200,95\n500,140\n200,180",
        500,
    ),
    "slow_slo": (
        "Slow 2xx Degradation",
        "200,240\n200,510\n201,640\n200,480\n204,790",
        500,
    ),
    "invalid_peak": (
        "Invalid Latencies (Boundary)",
        "200,-1\ntimeout,-1\n200,-5\n503,-2",
        500,
    ),
}

FILTER_MODES = (
    ("all", "All checks"),
    ("issues", "Issues only (slow / error / timeout)"),
    ("incidents", "Incident transitions only"),
)


def status(value):
    """Parse an HTTP status token ('timeout' or integer 100..599)."""
    if value.lower() == "timeout":
        return None
    code = int(value)
    if not 100 <= code <= 599:
        raise ValueError("status must be 100–599 or timeout")
    return code


def parse_threshold(value):
    """Parse and validate a positive slow-latency threshold in milliseconds."""
    text = str(value).strip()
    if not text:
        return 500
    try:
        threshold = int(text)
    except ValueError as exc:
        raise ValueError("Slow threshold (ms): enter a whole number between 1 and 60000.") from exc
    if not 1 <= threshold <= 60000:
        raise ValueError("Slow threshold (ms): enter a value between 1 and 60000.")
    return threshold


def _build_triage(inc_report, slow_count, error_count, timeout_count, recent_peak, total_checks, slow_threshold):
    if inc_report["open_incidents"] > 0:
        latest = inc_report["incidents"][-1]
        return {
            "level": "critical",
            "headline": f"INCIDENT OPEN · Incident #{latest['id']}",
            "advice": (
                f"Checkout is currently in an open outage (opened at Check #{latest['opened_at']}). "
                "Page on-call and inspect recent 5xx/timeout checks."
            ),
        }
    if slow_count > 0 or (recent_peak is not None and recent_peak > slow_threshold):
        return {
            "level": "warning",
            "headline": "ALL CLEAR · Slow 2xx Degradation",
            "advice": (
                f"No open outage, but {slow_count} successful 2xx check(s) exceeded {slow_threshold} ms. "
                "Investigate latency before timeouts cascade."
            ),
        }
    if error_count + timeout_count > 0:
        return {
            "level": "watch",
            "headline": "ALL CLEAR · Isolated Failures",
            "advice": (
                "Single-check failures occurred without consecutive-failure incidents. "
                "Continue monitoring for repeated failures."
            ),
        }
    return {
        "level": "healthy",
        "headline": "ALL CLEAR · Healthy",
        "advice": f"All {total_checks} checks succeeded within the {slow_threshold} ms threshold.",
    }


def analyze_replay(data, slow_threshold=500, filter_mode="all"):
    """Compute incident summary, timeline actions, latency bars, and triage verdict."""
    checks = parse(data["checks"], [status, int], "Recorded checks")
    flags = [s is not None and 200 <= s < 300 for s, _ in checks]
    recent_peak = peak([ms for _, ms in checks])
    inc_report = analyze_incidents(flags)

    timeline = []
    slow_count = 0
    error_count = 0
    timeout_count = 0
    max_valid_latency = max((ms for _, ms in checks if ms >= 0), default=0)
    scale_max = max(slow_threshold, max_valid_latency, 1)

    for index, ((code, ms), action) in enumerate(zip(checks, inc_report["actions"]), start=1):
        check_health = health(code, ms, slow_threshold=slow_threshold)
        if check_health == "slow":
            slow_count += 1
        elif check_health == "error":
            error_count += 1
        elif check_health == "timeout":
            timeout_count += 1

        action_kind = "none"
        if "opened" in action:
            action_kind = "opened"
        elif "recovered" in action:
            action_kind = "recovered"
        elif "ongoing" in action:
            action_kind = "ongoing"

        latency_pct = round(min(100.0, (ms / scale_max) * 100.0), 1) if ms >= 0 else 0.0
        timeline.append(
            {
                "check": index,
                "status_label": code if code is not None else "timeout",
                "latency": ms,
                "latency_pct": latency_pct,
                "health": check_health,
                "action": action,
                "action_kind": action_kind,
            }
        )

    valid_filter = filter_mode if filter_mode in {key for key, _ in FILTER_MODES} else "all"
    if valid_filter == "issues":
        filtered_timeline = [row for row in timeline if row["health"] != "healthy"]
    elif valid_filter == "incidents":
        filtered_timeline = [row for row in timeline if row["action_kind"] != "none"]
    else:
        filtered_timeline = list(timeline)

    total_checks = len(checks)
    success_count = sum(1 for flag in flags if flag)
    availability_pct = round((100.0 * success_count) / total_checks, 1)
    open_status_label = (
        f"OPEN ({inc_report['open_incidents']} active)"
        if inc_report["open_incidents"] > 0
        else "CLEAR (0 open)"
    )

    return {
        "total_checks": total_checks,
        "total_incidents": inc_report["total_incidents"],
        "open_incidents": inc_report["open_incidents"],
        "current_status": inc_report["current_status"],
        "open_status_label": open_status_label,
        "recent_peak": recent_peak,
        "recent_peak_label": "No valid reading" if recent_peak is None else f"{recent_peak} ms",
        "availability_pct": availability_pct,
        "slow_count": slow_count,
        "error_count": error_count,
        "timeout_count": timeout_count,
        "slow_threshold": slow_threshold,
        "threshold_pct": round(min(100.0, (slow_threshold / scale_max) * 100.0), 1),
        "filter_mode": valid_filter,
        "timeline": timeline,
        "filtered_timeline": filtered_timeline,
        "incidents": inc_report["incidents"],
        "triage": _build_triage(
            inc_report,
            slow_count,
            error_count,
            timeout_count,
            recent_peak,
            total_checks,
            slow_threshold,
        ),
    }


def evaluate(data, slow_threshold=500):
    """Return summary and timeline tables for the replay inputs."""
    replay = analyze_replay(data, slow_threshold=slow_threshold)
    return [
        (
            "Replay summary",
            ["Total incidents", "Current open status", "Recent peak", "2xx availability", "Slow 2xx checks"],
            [
                (
                    replay["total_incidents"],
                    replay["open_status_label"],
                    replay["recent_peak_label"],
                    f"{replay['availability_pct']}%",
                    replay["slow_count"],
                )
            ],
        ),
        (
            "Check timeline",
            ["Check", "HTTP status", "Latency (ms)", "Health", "Incident action"],
            [
                (row["check"], row["status_label"], row["latency"], row["health"], row["action"])
                for row in replay["timeline"]
            ],
        ),
    ]
