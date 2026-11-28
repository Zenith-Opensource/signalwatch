def health(status, latency):
        if status == "timeout" or status == None:
             return "timeout"
        if status >=200 and status<300 and latency <= 500:
             return "healthy"
        elif status >=200 and status<300 and latency > 500:
             return "slow"
        else:
             return "error"
             
             

def peak(samples):
    if len(samples) == 0:
         return None
    ans = samples[-3:]
    return max(ans) if max(ans) > -1 else None

def incidents(checks):
    samples = checks
    count = 0
    total = 0

    prev = samples[0]

    for i in range(1,len(samples)):
        if prev == False and samples[i] == False:
            count += 1

        elif samples[i] == True:
            if count > 0:
                total += 1
            count = 0
        prev = samples[i]    
    if count > 0:
        total += 1
    return total   
        
def success_rate(checks):
    if len(checks) == 0:
        return None
    ok = 0
    for status, latency in checks:
        if status is not None and 200 <= status < 300:
            ok += 1
    return round(ok * 100 / len(checks))
