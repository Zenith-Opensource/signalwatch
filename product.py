from collections.abc import Mapping
from workflows import health, health_breakdown, incident_timeline, incidents, peak
from inputs import parse
TITLE='SignalWatch'
PROMPT='Replay campus checkout checks and decide whether checkout needs attention.'
FIELDS=[('checks','Recorded checkout checks','HTTP status (100–599 or timeout), latency in milliseconds. Enter the oldest check first.','503,140\ntimeout,-1\n200,510\n503,180\n503,160')]
ACTION_LABELS={
    'open':'Incident opened',
    'ongoing':'Incident ongoing',
    'recovered':'Incident recovered',
    'warning':'1st failure (watching)',
    None:'-',
}
def status(value):
    if not isinstance(value,str):
        raise TypeError('status must be a string')
    if value.lower()=='timeout':
        return None
    code=int(value)
    if not 100<=code<=599:
        raise ValueError('status must be 100–599 or timeout')
    return code
def evaluate(data):
    if not isinstance(data,Mapping):
        raise TypeError('data must be a mapping')
    if 'checks' not in data:
        raise ValueError("missing 'checks' input")
    checks=parse(data['checks'],[status,int],'Recorded checks')
    flags=[s is not None and 200<=s<300 for s,_ in checks]
    recent=peak([ms for _,ms in checks])
    actions,open_now=incident_timeline(flags)
    summary=health_breakdown(checks)
    total=summary['total']
    avg_ms=summary['avg_latency']
    breakdown_rows=[
        (
            label,
            summary['counts'][label],
            f"{(summary['counts'][label]/total*100.0 if total else 0.0):.1f}%",
        )
        for label in ('healthy','slow','error','timeout')
    ]
    timeline_rows=[
        (
            i,
            'timeout' if s is None else s,
            ms,
            health(s,ms),
            ACTION_LABELS[action],
        )
        for i,((s,ms),action) in enumerate(zip(checks,actions),1)
    ]
    return [
        (
            'Replay summary',
            ['Total incidents','Current open status','Recent peak','Avg valid latency','2xx availability'],
            [(
                incidents(flags),
                'Open' if open_now else 'Clear',
                'No valid reading' if recent is None else f'{recent} ms',
                'No valid reading' if avg_ms is None else f'{avg_ms:.1f} ms',
                f"{summary['availability']:.1f}%",
            )],
        ),
        ('Health breakdown',['Status','Count','Share'],breakdown_rows),
        ('Check timeline',['Check','HTTP status','Latency (ms)','Health','Incident action'],timeline_rows),
    ]
