"""Local classroom server. Run from the folder containing workflows.py."""
from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs
import csv
from io import StringIO

from product import FIELDS, FILTER_MODES, PRESETS, PROMPT, TITLE, analyze_replay, parse_threshold

ROOT = Path(__file__).resolve().parent


def _render_presets(active_preset):
    buttons = []
    for key, (label, _, _) in PRESETS.items():
        cls = "preset-btn active" if key == active_preset else "preset-btn"
        buttons.append(
            f'<button type="submit" name="preset" value="{escape(key)}" '
            f'class="{cls}" formnovalidate>{escape(label)}</button>'
        )
    return (
        '<div class="presets-box"><span class="presets-label">Quick scenarios</span>'
        f'<div class="presets-row">{"".join(buttons)}</div></div>'
    )


def _render_controls(threshold_raw, filter_mode):
    options = []
    for key, label in FILTER_MODES:
        selected = " selected" if key == filter_mode else ""
        options.append(f'<option value="{escape(key)}"{selected}>{escape(label)}</option>')
    return (
        '<div class="controls-row">'
        '<div><label for="slow_threshold">Slow threshold (ms)</label>'
        '<small>2xx responses above this are slow (default 500).</small>'
        f'<input id="slow_threshold" name="slow_threshold" type="number" min="1" max="60000" '
        f'value="{escape(str(threshold_raw))}" required></div>'
        '<div><label for="filter_mode">Timeline filter</label>'
        '<small>Filter rows shown in the check timeline.</small>'
        f'<select id="filter_mode" name="filter_mode">{"".join(options)}</select></div>'
        '</div>'
    )


def _render_signal_strip(timeline, threshold):
    tiles = []
    for row in timeline:
        marker = ""
        if row["action_kind"] == "opened":
            marker = '<span class="strip-marker open" title="Incident opened">OPEN</span>'
        elif row["action_kind"] == "recovered":
            marker = '<span class="strip-marker rec" title="Incident recovered">REC</span>'
        elif row["action_kind"] == "ongoing":
            marker = '<span class="strip-marker ong" title="Incident ongoing">...</span>'

        lat_text = f"{row['latency']} ms" if row["latency"] >= 0 else "invalid"
        tip = (
            f"Check #{row['check']}: HTTP {row['status_label']}, {lat_text}, "
            f"{row['health']} ({row['action']})"
        )
        tiles.append(
            f'<div class="strip-tile health-{escape(row["health"])}" title="{escape(tip)}">'
            f'<span class="strip-id">#{row["check"]}</span>'
            f'<span class="strip-code">{escape(str(row["status_label"]))}</span>'
            f'<span class="strip-lat">{escape(lat_text)}</span>'
            f'{marker}</div>'
        )

    return (
        '<section><h2>Signal strip</h2>'
        '<p class="strip-caption">Chronological check heartbeat (left to right) with '
        f'<strong>{threshold} ms</strong> slow threshold and incident open/recovery markers.</p>'
        '<div class="strip-legend">'
        '<span class="legend-item"><i class="dot health-healthy"></i>healthy</span>'
        '<span class="legend-item"><i class="dot health-slow"></i>slow 2xx</span>'
        '<span class="legend-item"><i class="dot health-error"></i>error</span>'
        '<span class="legend-item"><i class="dot health-timeout"></i>timeout</span>'
        '</div>'
        f'<div class="signal-strip">{"".join(tiles)}</div></section>'
    )


def _render_results(replay):
    kpis = (
        '<section class="kpi-section"><h2>Replay summary</h2>'
        '<div class="kpi-grid">'
        f'<div class="kpi-card"><span class="kpi-label">Total incidents</span>'
        f'<strong class="kpi-value">{replay["total_incidents"]}</strong></div>'
        f'<div class="kpi-card"><span class="kpi-label">Current open status</span>'
        f'<strong class="kpi-value status-{escape(replay["current_status"].lower())}">'
        f'{escape(replay["open_status_label"])}</strong></div>'
        f'<div class="kpi-card"><span class="kpi-label">Recent peak (last 3 valid)</span>'
        f'<strong class="kpi-value">{escape(replay["recent_peak_label"])}</strong></div>'
        f'<div class="kpi-card"><span class="kpi-label">2xx availability · Slow</span>'
        f'<strong class="kpi-value">{replay["availability_pct"]}% · {replay["slow_count"]} slow</strong></div>'
        '</div></section>'
    )

    strip = _render_signal_strip(replay["timeline"], replay["slow_threshold"])

    rows_html = []
    for row in replay["filtered_timeline"]:
        if row["latency"] < 0:
            lat_cell = f'<span class="lat-invalid">{row["latency"]} (invalid)</span>'
        else:
            bar_cls = "bar-slow" if row["latency"] > replay["slow_threshold"] else "bar-ok"
            lat_cell = (
                f'<div class="lat-wrap"><span>{row["latency"]} ms</span>'
                f'<div class="lat-track" title="Threshold: {replay["slow_threshold"]} ms">'
                f'<div class="lat-threshold" style="left:{replay["threshold_pct"]}%"></div>'
                f'<div class="lat-fill {bar_cls}" style="width:{row["latency_pct"]}%"></div>'
                '</div></div>'
            )

        action_badge = (
            f'<span class="action-pill action-{escape(row["action_kind"])}">'
            f'{escape(row["action"])}</span>'
            if row["action_kind"] != "none"
            else '<span class="muted">—</span>'
        )
        health_badge = (
            f'<span class="health-pill health-{escape(row["health"])}">'
            f'{escape(row["health"])}</span>'
        )
        rows_html.append(
            f'<tr><td>#{row["check"]}</td>'
            f'<td><code>{escape(str(row["status_label"]))}</code></td>'
            f'<td>{lat_cell}</td>'
            f'<td>{health_badge}</td>'
            f'<td>{action_badge}</td></tr>'
        )

    shown_count = len(replay["filtered_timeline"])
    total_count = replay["total_checks"]
    filter_note = (
        f'<p class="filter-note">Showing {shown_count} of {total_count} checks.</p>'
        if shown_count != total_count
        else ""
    )
    timeline_section = (
        f'<section><h2>Check timeline</h2>{filter_note}'
        '<div class="scroll"><table><thead><tr>'
        '<th>Check</th><th>HTTP status</th><th>Latency</th><th>Health</th><th>Incident action</th>'
        f'</tr></thead><tbody>{"".join(rows_html)}</tbody></table></div>'
        + ("" if rows_html else '<p class="muted">No checks match the selected filter.</p>')
        + '</section>'
    )

    incident_rows = []
    for inc in replay["incidents"]:
        rec_label = f"Check #{inc['recovered_at']}" if inc["recovered_at"] is not None else "Still open"
        inc_cls = "open" if inc["status"] == "Open" else "recovered"
        incident_rows.append(
            f'<tr><td>Incident #{inc["id"]}</td>'
            f'<td>Check #{inc["opened_at"]} <span class="muted">(1st fail #{inc["started_at"]})</span></td>'
            f'<td>{escape(rec_label)}</td>'
            f'<td>{inc["failed_checks"]} check(s)</td>'
            f'<td><span class="action-pill action-{inc_cls}">{escape(inc["status"])}</span></td></tr>'
        )
    ledger_section = (
        '<section><h2>Incident ledger</h2>'
        + (
            '<div class="scroll"><table><thead><tr>'
            '<th>Incident</th><th>Opened</th><th>Recovered</th><th>Failed checks</th><th>Status</th>'
            f'</tr></thead><tbody>{"".join(incident_rows)}</tbody></table></div>'
            if incident_rows
            else '<p class="muted">No incidents opened (fewer than 2 consecutive failed checks).</p>'
        )
        + '</section>'
    )

    return kpis + strip + timeline_section + ledger_section


def render(values):
    """Render the full HTML page from query/form values."""
    preset_key = values.get("preset", "").strip()
    if preset_key in PRESETS:
        _, preset_checks, preset_threshold = PRESETS[preset_key]
        values = {
            "checks": preset_checks,
            "slow_threshold": str(preset_threshold),
            "filter_mode": "all",
            "preset": preset_key,
        }

    threshold_raw = values.get("slow_threshold", "500")
    filter_mode = values.get("filter_mode", "all")
    if filter_mode not in {key for key, _ in FILTER_MODES}:
        filter_mode = "all"

    inputs = [_render_presets(preset_key)]
    for key, label, hint, example in FIELDS:
        value = values.get(key, example)
        inputs.append(
            f'<label for="{key}">{escape(label)}</label><small>{escape(hint)}</small>'
            f'<textarea id="{key}" name="{key}" rows="{min(8, max(3, example.count(chr(10)) + 1))}" required>'
            f"{escape(value)}</textarea>"
        )
    inputs.append(_render_controls(threshold_raw, filter_mode))

    try:
        threshold = parse_threshold(threshold_raw)
        datasets = {}
        for key, label, _, example in FIELDS:
            rows = list(csv.reader(StringIO(values.get(key, example).strip()), strict=True))
            if not rows or len(rows) > 200 or any(not row or any(not v.strip() for v in row) for row in rows):
                raise ValueError(f"{label}: enter 1 to 200 complete rows.")
            datasets[key] = rows
        replay = analyze_replay(datasets, slow_threshold=threshold, filter_mode=filter_mode)
        result = _render_results(replay)
    except (ValueError, csv.Error) as e:
        result = '<section role="alert"><h2>Check your input</h2><p>' + escape(str(e)) + "</p></section>"

    return Template((ROOT / "index.html").read_text(encoding="utf-8")).substitute(
        title=TITLE,
        prompt=PROMPT,
        fields="".join(inputs),
        result=result,
    )


class Handler(BaseHTTPRequestHandler):
    def respond(self, data, content_type):
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/style.css":
            self.respond((ROOT / "style.css").read_bytes(), "text/css; charset=utf-8")
        elif self.path == "/":
            self.respond(render({}).encode("utf-8"), "text/html; charset=utf-8")
        else:
            self.send_error(404)

    def do_POST(self):
        if self.path != "/":
            return self.send_error(404)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 <= size <= 64000:
                return self.send_error(413)
            values = parse_qs(self.rfile.read(size).decode("utf-8"), keep_blank_values=True)
        except (ValueError, UnicodeError):
            return self.send_error(400)
        self.respond(
            render({key: v[0] for key, v in values.items()}).encode("utf-8"),
            "text/html; charset=utf-8",
        )


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    port = parser.parse_args().port
    server = HTTPServer(("127.0.0.1", port), Handler)
    print(f"{TITLE} is running at http://127.0.0.1:{port}. Press Ctrl+C to stop.", flush=True)
    server.serve_forever()
