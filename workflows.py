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
    return max(samples, default=None)

def incidents(checks):
    return checks.count(False)
