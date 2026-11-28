from collections import Counter

from workflows import health, incident_events, peak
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
    health_results=[health(s,ms) for s,ms in checks]
    actions, total_incidents, incident_open = incident_events(flags)
    recent=peak([ms for _,ms in checks])
    attention=sum(result != 'healthy' for result in health_results)
    health_counts=Counter(health_results)
    return [
        ('Replay summary', ['Incidents', 'Incident status', 'Recent peak', 'Attention checks'], [(
            total_incidents,
            'Open' if incident_open else 'No open incident',
            'No valid reading' if recent is None else f'{recent} ms',
            attention,
        )]),
        ('Health breakdown', ['Healthy', 'Slow', 'Error', 'Timeout'], [(
            health_counts['healthy'], health_counts['slow'], health_counts['error'], health_counts['timeout'],
        )]),
        ('Check timeline', ['Check', 'HTTP status', 'Latency (ms)', 'Health', 'Incident action'], [
            (i, s if s is not None else 'timeout', ms, result, action)
            for i, ((s, ms), result, action) in enumerate(zip(checks, health_results, actions), 1)
        ]),
    ]
