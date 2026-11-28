from workflows import health,peak,incidents
from handover import handover,timeline_actions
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
    note=handover(checks)
    actions=timeline_actions(flags)
    state='Open (since check %d)'%note['opened_at'] if note['open'] else 'None open'
    return [('Replay summary',['Total incidents','Currently open','Recent peak (last 3 checks)'],[(incidents(flags),state,'No valid reading' if recent is None else f'{recent} ms')]),
            ('Shift handover',['Handover note'],[(note['text'],)]),
            ('Check timeline',['Check','HTTP status','Latency (ms)','Health','Incident action'],[(i,'timeout' if s is None else s,ms,health(s,ms),actions[i-1]) for i,(s,ms) in enumerate(checks,1)])]
