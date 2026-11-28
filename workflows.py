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


def detect_anomaly(samples):
    valid_samples = [x for x in samples if x >= 0]

    if len(valid_samples) < 4:
        return None

    baseline_samples = valid_samples[:-1]
    latest = valid_samples[-1]

    sorted_samples = sorted(baseline_samples)
    middle = len(sorted_samples) // 2

    if len(sorted_samples) % 2 == 0:
        baseline = (
            sorted_samples[middle - 1] + sorted_samples[middle]
        ) / 2
    else:
        baseline = sorted_samples[middle]

    if latest > baseline * 3 and latest > baseline:
        return {
            "anomaly": True,
            "baseline": baseline,
            "latest": latest
        }

    return {
        "anomaly": False,
        "baseline": baseline,
        "latest": latest
    }