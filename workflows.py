
def health(status, latency):
    if status is None:
        return "timeout"
    elif status < 200 or status > 299:
        return "error"
    elif latency > 500:
        return "slow"
    else:
        return "healthy"


def peak(samples):
    recent = samples[-3:]

    valid = []
    for value in recent:
        if value >= 0:
            valid.append(value)

    if len(valid) == 0:
        return None

    return max(valid)



def incidents(checks):
    count = 0
    streak = 0

    for check in checks:
        if check == False:
            streak += 1

            if streak == 2:
                count += 1

        else:
            streak = 0

    return count


def handover_report(checks):
    """
    Analyzes check failures to track incident lifecycles.
    checks: list of booleans where True = failed check, False = healthy check.
    An incident opens on the second consecutive failure and closes on recovery.
    """
    total = 0
    streak = 0
    current_incident = None
    all_incidents = []

    for number, failed in enumerate(checks, start=1):
        if failed:
            streak += 1
            if streak == 2:
                total += 1
                current_incident = {
                    "opened_at": number,
                    "last_check": number,
                    "recovered_at": None
                }
                all_incidents.append(current_incident)
            elif streak > 2 and current_incident is not None:
                current_incident["last_check"] = number
        else:
            if current_incident is not None:
                current_incident["recovered_at"] = number
                current_incident = None
            streak = 0

    return {
        "total_incidents": total,
        "open_incidents": 1 if current_incident is not None else 0,
        "latest_incident": all_incidents[-1] if all_incidents else None
    }
