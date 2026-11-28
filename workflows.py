def health(status, latency):
    if status is None:
        return "timeout"
    if not(200<= status <= 299):
        return "error"
    if latency >500:
        return "Slow"
    return "healthy"

def peak(samples):
    window = samples[-3:] if isinstance(samples, (list, tuple)) else list(samples)[-3:]
    valid = [ms for ms in window if ms >= 0]
    return max(valid, default=None)

def incidents(checks):
    streak = 0
    count = 0
    for healthy in checks:
        if healthy:
            streak = 0
        else:
            streak += 1
            if streak == 2:
                count += 1
    return count