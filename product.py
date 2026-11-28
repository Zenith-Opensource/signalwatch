from workflows import health,peak,incidents
from inputs import parse
TITLE='SignalWatch'
PROMPT='Replay campus checkout checks and decide whether checkout needs attention.'
FIELDS=[('checks','Recorded checkout checks','HTTP status (100–599 or timeout), latency in milliseconds. Enter the oldest check first.','503,140\ntimeout,-1\n200,510\n503,180\n503,160')]
def status(value):
    if value.lower()=='timeout':
        return None
    code=int(value)
    if not 100<=code<=599:
        raise ValueError('status must be 100–599 or timeout')
    return code
def evaluate(data):
    checks=parse(data['checks'],[status,int],'Recorded checks')
    flags=[s is not None and 200<=s<300 for s,_ in checks]
    recent=peak([ms for _,ms in checks])
    return [('Replay summary',['Incidents','Recent peak'],[(incidents(flags),'No valid reading' if recent is None else f'{recent} ms')]),
            ('Check timeline',['Check','HTTP status','Latency (ms)','Health'],[(i,s or 'timeout',ms,health(s,ms)) for i,(s,ms) in enumerate(checks,1)])]


from workflows import health, peak, incidents, handover_report
from inputs import parse

TITLE = 'SignalWatch'
PROMPT = 'Replay campus checkout checks and decide whether checkout needs attention.'
FIELDS = [('checks', 'Recorded checkout checks', 'HTTP status (100–599 or timeout), latency in milliseconds. Enter the oldest check first.', '503,140\ntimeout,-1\n200,510\n503,180\n503,160')]

def status(value):
    if value.lower() == 'timeout':
        return None
    code = int(value)
    if not 100 <= code <= 599:
        raise ValueError('status must be 100–599 or timeout')
    return code

def evaluate(data):
    checks = parse(data['checks'], [status, int], 'Recorded checks')
    
    # In SignalWatch: healthy is status 200..299
    healthy_flags = [s is not None and 200 <= s < 300 for s, _ in checks]
    failures = [not h for h in healthy_flags]  # True = failed
    
    recent = peak([ms for _, ms in checks])
    report = handover_report(failures)
    
    # Format latest incident details for on-call shift
    latest = report['latest_incident']
    if latest:
        if latest['recovered_at']:
            latest_status = f"Resolved at check #{latest['recovered_at']}"
        else:
            latest_status = f"OPEN since check #{latest['opened_at']}"
    else:
        latest_status = "No incidents recorded"

    return [
        ('Replay summary', ['Incidents', 'Recent peak'], [
            (incidents(healthy_flags), 'No valid reading' if recent is None else f'{recent} ms')
        ]),
        ('Shift Handover Report', ['Total incidents', 'Open incidents', 'Shift status', 'Latest incident details'], [
            (
                report['total_incidents'],
                report['open_incidents'],
                'Action required (Active Outage)' if report['open_incidents'] > 0 else 'All clear (Stable)',
                latest_status
            )
        ]),
        ('Check timeline', ['Check', 'HTTP status', 'Latency (ms)', 'Health'], [
            (i, s or 'timeout', ms, health(s, ms)) for i, (s, ms) in enumerate(checks, 1)
        ])
    ]