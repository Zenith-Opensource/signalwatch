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
    return checks.count(False)
