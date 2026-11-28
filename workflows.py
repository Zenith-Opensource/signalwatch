def health(status, latency):
    if status is None:
        return "timeout"
    if not (200 <= status < 300):
        return "error"
    if latency > 500:
        return "slow"
    return "healthy"

def peak(samples):
    recent_valid = [j for j in samples[-3:] if j >= 0]
    return max(recent_valid, default=None)

def incidents(checks):
    found_first=False
    found_second=False
    count=0
    for i in checks:
        if not found_first:
            if not i and not found_second:
                found_first=True
            elif i and found_second:
                found_second=False
            else :
                continue
        else:
            if not i :
                found_second=True
                count+=1
                found_first=False
            else:
                found_first=False
    return count



