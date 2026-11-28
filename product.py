from workflows import health, peak, incidents, incident_timeline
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

def build_handover_report(checks, flags, timeline):
    """Create a short report for the engineer taking over the shift."""

    if not checks:
        return "No checks recorded. Service state cannot be determined."

    latest_number = len(checks)
    latest_status, latest_latency = checks[-1]
    latest_health = health(latest_status, latest_latency)

    status_text = (
        "timeout" if latest_status is None else str(latest_status)
    )

    open_incidents = [
        item for item in timeline
        if item["status"] == "OPEN"
    ]

    if open_incidents:
        incident = open_incidents[-1]
        return (
            f"Incident #{incident['number']} is OPEN. "
            f"It started at check {incident['opened_at']}. "
            f"Latest check #{latest_number}: HTTP {status_text}, "
            f"{latest_latency} ms, health: {latest_health}."
        )

    return (
        f"No active incidents. "
        f"Latest check #{latest_number}: HTTP {status_text}, "
        f"{latest_latency} ms, health: {latest_health}."
    )

def evaluate(data):

    checks = parse(data['checks'], [status, int], 'Recorded checks')

    flags = [
        s is not None and 200 <= s < 300
        for s, _ in checks
    ]

    recent = peak([ms for _, ms in checks])

    timeline = incident_timeline(flags)
    handover_report = build_handover_report(
    checks, flags, timeline
)

    open_incidents = [
        incident for incident in timeline
        if incident["status"] == "OPEN"
    ]

    current_state = "OPEN" if open_incidents else "CLEAR"

    summary = [
        (
            'Replay summary',
            ['Total incidents', 'Current state', 'Recent peak'],
            [(
                incidents(flags),
                current_state,
                'No valid reading' if recent is None else f'{recent} ms'
            )]
        ),

        (
            'Incident timeline',
            ['Incident', 'Opened at check', 'Recovered at check', 'Status'],
            [
                (
                    item["number"],
                    item["opened_at"],
                    item["recovered_at"] if item["recovered_at"] is not None else 'Not recovered',
                    item["status"]
                )
                for item in timeline
            ]
        ),

        (
    'Shift handover report',
    ['Handover summary'],
    [(handover_report,)]
),

        (
            'Check timeline',
            ['Check', 'HTTP status', 'Latency (ms)', 'Health'],
            [
                (i, s if s is not None else 'timeout', ms, health(s, ms))
                for i, (s, ms) in enumerate(checks, 1)
            ]
        )
    ]

    return summary

