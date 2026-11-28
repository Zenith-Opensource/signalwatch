def health(status, latency):
    if status is None:
        return "timeout"
    if status < 200 or status >= 300:
        return "error"
    if latency > 500:
        return "slow"
    return "healthy"

def peak(samples):
    recent_samples = samples[-3:]

    valid_samples = [x for x in recent_samples if x >= 0]

    return max(valid_samples, default=None)

def incidents(checks):
    incident_count = 0
    previous_failed = False
    incident_open = False

    for check in checks:
        if check == False:
            if previous_failed and not incident_open:
                incident_count += 1
                incident_open = True

            previous_failed = True

        else:
            previous_failed = False
            incident_open = False

    return incident_count
