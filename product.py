from workflows import health, peak, incidents, detect_anomaly
from inputs import parse

TITLE = 'SignalWatch'
PROMPT = 'Replay campus checkout checks and decide whether checkout needs attention.'

FIELDS = [
    (
        'checks',
        'Recorded checkout checks',
        'HTTP status (100–599 or timeout), latency in milliseconds. Enter the oldest check first.',
        '503,140\ntimeout,-1\n200,510\n503,180\n503,160'
    )
]


def status(value):
    if value.lower() == 'timeout':
        return None

    code = int(value)

    if not 100 <= code <= 599:
        raise ValueError('status must be 100–599 or timeout')

    return code


def evaluate(data):
    checks = parse(data['checks'], [status, int], 'Recorded checks')

    flags = [
        s is not None and 200 <= s < 300
        for s, _ in checks
    ]

    recent = peak([ms for _, ms in checks])

    # Keep the original replay summary.
    summary = (
        'Replay summary',
        ['Incidents', 'Recent peak'],
        [[
            incidents(flags),
            'No valid reading' if recent is None else f'{recent} ms'
        ]]
    )

    # Keep the original check timeline.
    timeline = (
        'Check timeline',
        ['Check', 'HTTP status', 'Latency (ms)', 'Health'],
        [
            (i, s if s is not None else 'timeout', ms, health(s, ms))
            for i, (s, ms) in enumerate(checks, 1)
        ]
    )

    # Track when incidents open and clear.
    incident_rows = []
    previous_failed = False
    incident_open = False
    opening_check = None

    for i, (s, ms) in enumerate(checks, 1):
        successful = s is not None and 200 <= s < 300

        if not successful:
            if previous_failed and not incident_open:
                incident_open = True
                opening_check = i

                incident_rows.append((
                    i,
                    'OPENED',
                    'Second consecutive failed check'
                ))

            elif incident_open:
                incident_rows.append((
                    i,
                    'STILL OPEN',
                    'Checkout has not recovered'
                ))

            previous_failed = True

        else:
            if incident_open:
                incident_rows.append((
                    i,
                    'CLEARED',
                    'Successful response received'
                ))

            incident_open = False
            opening_check = None
            previous_failed = False

    if not incident_rows:
        incident_rows.append(('-', 'NO INCIDENT', 'No incident was opened'))

    activity = (
        'Incident activity',
        ['Check', 'Action', 'Details'],
        incident_rows
    )

    # Create a short handover for the next person monitoring checkout.
    if incident_open:
        last_check = len(checks)
        last_status, last_latency = checks[-1]

        handover_message = (
            f'Incident opened at check {opening_check}. '
            f'It is still open after check {last_check}. '
            f'Last status: {last_status if last_status is not None else "timeout"}; '
            f'last latency: {last_latency} ms. '
            'Further investigation is required.'
        )
        current_state = 'OPEN'
    else:
        handover_message = 'No open incident. Checkout has no unresolved incident.'
        current_state = 'CLEAR'

    handover = (
        'Handover report',
        ['Current state', 'Summary'],
        [[current_state, handover_message]]
    )

        # Smart Anomaly Detection
    anomaly_result = detect_anomaly([ms for _, ms in checks])

    if anomaly_result is None:
        anomaly_status = 'INSUFFICIENT DATA'
        anomaly_message = 'Not enough valid readings to detect anomalies.'

    elif anomaly_result['anomaly']:
        anomaly_status = 'ANOMALY DETECTED'
        anomaly_message = (
            f"Unusual latency detected! Baseline: "
            f"{anomaly_result['baseline']} ms; "
            f"Latest: {anomaly_result['latest']} ms."
        )

    else:
        anomaly_status = 'NORMAL'
        anomaly_message = (
            f"No unusual latency detected. Baseline: "
            f"{anomaly_result['baseline']} ms; "
            f"Latest: {anomaly_result['latest']} ms."
        )

    anomaly = (
        'Smart Anomaly Detection',
        ['Status', 'Details'],
        [[anomaly_status, anomaly_message]]
    )

    return [summary, timeline, activity, handover, anomaly]
