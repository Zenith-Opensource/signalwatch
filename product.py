from workflows import health, peak, incidents
from inputs import parse

TITLE = 'SignalWatch'
PROMPT = 'Replay campus checkout checks and decide whether checkout needs attention.'
FIELDS = [
    (
        'checks',
        'Recorded checkout checks',
        'HTTP status (100–599 or timeout), latency in milliseconds. Enter the oldest check first.',
        '503,140\ntimeout,-1\n200,510\n503,180\n503,160',
    )
]


def status(value):
    if value.lower() == 'timeout':
        return None
    code = int(value)
    if not 100 <= code <= 599:
        raise ValueError('status must be 100–599 or timeout')
    return code


def analyze_timeline(checks):
    streak = 0
    incident_count = 0
    active_incident = None
    opened_at = None
    timeline_rows = []

    for index, (code, ms) in enumerate(checks, 1):
        check_health = health(code, ms)
        is_healthy = check_health in ('healthy', 'slow')

        if is_healthy:
            if active_incident is not None:
                action = f'Close incident {active_incident}'
                active_incident = None
                opened_at = None
            elif streak == 1:
                action = 'Recovered (isolated failure)'
            else:
                action = 'No change'
            streak = 0
        else:
            streak += 1
            if streak == 1:
                action = 'First failure'
            elif streak == 2:
                incident_count += 1
                active_incident = incident_count
                opened_at = index
                action = f'Open incident {incident_count}'
            else:
                action = f'Incident {active_incident} ongoing'

        display_status = 'timeout' if code is None else code
        timeline_rows.append((index, display_status, ms, check_health, action))

    return timeline_rows, active_incident, opened_at, streak


def build_handover(checks):
    if not checks:
        return {
            'decision': 'No data',
            'active_incident': 'None',
            'last_check': 'No checks recorded',
            'note': 'Submit at least one recorded check to generate an on-call shift handover.',
        }

    _, active_incident, opened_at, streak = analyze_timeline(checks)
    recent = peak([ms for _, ms in checks])
    peak_text = 'No valid reading' if recent is None else f'{recent} ms'

    last_index = len(checks)
    last_code, last_ms = checks[-1]
    last_health = health(last_code, last_ms)
    last_status_text = 'timeout' if last_code is None else str(last_code)
    last_check_text = f'Check {last_index}: {last_status_text} / {last_ms} ms ({last_health})'

    if active_incident is not None:
        decision = 'Escalate now'
        active_text = f'Incident {active_incident} (opened at check {opened_at}, {streak} consecutive failures)'
        note = (
            f'Incident {active_incident} is currently open since check {opened_at} '
            f'({streak} consecutive failures). Last check was {last_status_text} ({last_health}) '
            f'at {last_ms} ms; recent valid peak latency is {peak_text}.'
        )
    elif streak == 1:
        decision = 'Monitor closely'
        active_text = 'None (1 unconfirmed failure on latest check)'
        note = (
            f'No incident is open yet, but check {last_index} failed ({last_status_text}, {last_health}). '
            f'Watch the next check closely; recent valid peak latency is {peak_text}.'
        )
    else:
        decision = 'Normal operations'
        active_text = 'None'
        note = (
            f'Checkout is currently healthy with no open incidents. '
            f'Last check ({last_status_text}, {last_ms} ms) succeeded; recent valid peak latency is {peak_text}.'
        )

    return {
        'decision': decision,
        'active_incident': active_text,
        'last_check': last_check_text,
        'note': note,
    }


def evaluate(data):
    checks = parse(data['checks'], [status, int], 'Recorded checks')
    flags = [s is not None and 200 <= s < 300 for s, _ in checks]
    recent = peak([ms for _, ms in checks])
    timeline_rows, active_incident, _, _ = analyze_timeline(checks)
    handover = build_handover(checks)

    total_incidents = incidents(flags)
    current_status = (
        f'Open (Incident {active_incident})'
        if active_incident is not None
        else 'Clear (no open incident)'
    )
    peak_display = 'No valid reading' if recent is None else f'{recent} ms'

    return [
        (
            'Replay summary',
            ['Total incidents', 'Current status', 'Recent peak'],
            [(total_incidents, current_status, peak_display)],
        ),
        (
            'Shift handover brief',
            ['Shift action', 'Active incident', 'Last check', 'Handover note'],
            [(handover['decision'], handover['active_incident'], handover['last_check'], handover['note'])],
        ),
        (
            'Check timeline',
            ['Check', 'HTTP status', 'Latency (ms)', 'Health', 'Incident action'],
            timeline_rows,
        ),
    ]