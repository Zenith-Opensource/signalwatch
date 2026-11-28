def health(status, latency):
    if status is None:
        return "timeout"
    elif 200 <= status <= 299:
        if latency <= 500:
            return "healthy"
        else:
            return "slow"
    else:
        return "error"

def peak(samples):
    recent = samples[-3:]
    valid_samples =[]
    for value in recent:
        if value >= 0:
            valid_samples.append(value)
    return max(valid_samples, default=None)

def incidents(checks):
    incident_count = 0
    count = 0
    for check in checks:
        if check is False:
            count += 1

            if count == 2:
                incident_count += 1
        else:
            count = 0

    return incident_count
