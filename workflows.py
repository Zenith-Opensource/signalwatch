def health(status, latency):
    if status is None:
        return "timeout"
    if status < 200 or status > 299:
        return "error"
    if latency > 500:
        return "slow"
    return "healthy"


def peak(samples):
    recent = samples[-3:]
    valid = []

    for sample in recent:
        if sample >= 0:
            valid.append(sample)

    if len(valid) == 0:
        return None

    return max(valid)


def incidents(checks):
    count = 0
    previous_failed = False
    incident_open = False

    for healthy in checks:
        if healthy:
            previous_failed = False
            incident_open = False
        else:
            if previous_failed and not incident_open:
                count += 1
                incident_open = True
            previous_failed = True

    return count
