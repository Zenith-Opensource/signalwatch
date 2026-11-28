
def health(status, latency):
    """
    Classify the health of an API check.
    """

    if status is None:
        return "timeout"

    if not 200 <= status < 300:
        return "error"

    if latency > 500:
        return "slow"

    return "healthy"


def peak(samples):
    """
    Return the maximum valid latency among the last three positions.
    Negative latency readings are invalid.
    """

    recent_samples = samples[-3:]

    valid_samples = [
        sample for sample in recent_samples
        if sample >= 0
    ]

    if not valid_samples:
        return None

    return max(valid_samples)


def incidents(checks):
    """
    Count incidents formed by at least two consecutive failures.
    True means success; False means failure.
    """

    incident_count = 0
    failure_streak = 0

    for check in checks:

        if check is False:
            failure_streak += 1

            if failure_streak == 2:
                incident_count += 1

        else:
            failure_streak = 0

    return incident_count


def incident_timeline(checks):
    """
    Return detailed incident records with opening and recovery checks.

    True = successful check
    False = failed check
    """

    timeline = []
    failure_streak = 0
    active_incident = None

    for check_number, check in enumerate(checks, start=1):

        if check is False:
            failure_streak += 1

            # Open an incident on the second consecutive failure
            if failure_streak == 2:
                active_incident = {
                    "number": len(timeline) + 1,
                    "opened_at": check_number,
                    "recovered_at": None,
                    "status": "OPEN"
                }

                timeline.append(active_incident)

        else:
            # A successful check recovers an open incident
            if active_incident is not None:
                active_incident["recovered_at"] = check_number
                active_incident["status"] = "CLOSED"
                active_incident = None

            failure_streak = 0

    return timeline
