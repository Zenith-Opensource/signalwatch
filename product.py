from workflows import health, peak, incidents, handover_report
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
    report = handover_report(flags)
    incident_rows = [
    (
        i,
        incident["opened_at"],
        incident["cleared_at"] if incident["cleared_at"] is not None else "Still open"
    )
    for i, incident in enumerate(report["incidents"], start=1)
    ]
    return [
    ('Replay summary',
     ['Incidents', 'Recent peak'],
     [(incidents(flags), 'No valid reading' if recent is None else f'{recent} ms')]),

    ('Check timeline',
     ['Check', 'HTTP status', 'Latency (ms)', 'Health'],
     [(i, s or 'timeout', ms, health(s, ms))
      for i, (s, ms) in enumerate(checks, 1)]),

    ('Incident handover report',
     ['Incident', 'Opened at check', 'Cleared at check'],
     incident_rows),

    ('Handover status',
     ['Current status', 'Last check'],
     [(report['status'], report['last_check'] or 'No checks')])
    ]
