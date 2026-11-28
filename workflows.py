def health(status, latency):
    if status is None:
        return "timeout"
    if not 200 <= status <= 299:
        return "error"
    if latency > 500:
        return "slow"
    return "healthy"

def peak(samples):
    recent = samples[-3:]
    valid = []
    for value in recent:
        if value >= 0:
            valid.append(value)
    return max(valid, default=None)


def incidents(checks):
    incident_count = 0
    consecutive_failures = 0
    for check in checks:
        if check is False:
            consecutive_failures += 1
            if consecutive_failures == 2:
                incident_count += 1
        else:
            consecutive_failures = 0
    return incident_count


def handover_report(checks):
    incident_details = []
    consecutive_failures = 0
    current_incident = None

    for check_number, check in enumerate(checks, start=1):

        if check is False:
            consecutive_failures += 1

            if consecutive_failures == 2:
                current_incident = {
                    "opened_at": check_number,
                    "cleared_at": None
                }
                incident_details.append(current_incident)

        else:
            if current_incident is not None:
                current_incident["cleared_at"] = check_number
                current_incident = None

            consecutive_failures = 0

    if not checks:
        last_check = None
        status = "no_checks"
    else:
        last_check = "failed" if checks[-1] is False else "passed"
        status = "open" if current_incident is not None else "clear"

    return {
        "total_incidents": len(incident_details),
        "incidents": incident_details,
        "status": status,
        "last_check": last_check
    }