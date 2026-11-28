"""Local classroom server. Run from the folder containing workflows.py."""
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from urllib.parse import parse_qs, urlsplit
import csv
from io import StringIO
from product import TITLE, PROMPT, FIELDS, evaluate

ROOT = Path(__file__).resolve().parent

BADGE_CLASSES = {
    'healthy': 'badge-healthy',
    'Clear': 'badge-healthy',
    'Incident recovered': 'badge-healthy',
    'slow': 'badge-slow',
    '1st failure (watching)': 'badge-slow',
    'error': 'badge-error',
    'Open': 'badge-error',
    'Incident opened': 'badge-error',
    'Incident ongoing': 'badge-error',
    'timeout': 'badge-timeout',
}

def render_cell(value):
    text = str(value)
    badge = BADGE_CLASSES.get(text)
    if badge:
        return f'<td><span class="badge {badge}">{escape(text)}</span></td>'
    return f'<td>{escape(text)}</td>'

def render(values):
    inputs = []
    for key, label, hint, example in FIELDS:
        value = values.get(key, example)
        inputs.append(f'<label for="{key}">{escape(label)}</label><small>{escape(hint)}</small>'
                      f'<textarea id="{key}" name="{key}" rows="{min(6,max(2,example.count(chr(10))+1))}" required>{escape(value)}</textarea>')
    try:
        datasets = {}
        for key, label, _, example in FIELDS:
            rows = list(csv.reader(StringIO(values.get(key, example).strip()), strict=True))
            if not rows or len(rows)>200 or any(not row or any(not v.strip() for v in row) for row in rows):
                raise ValueError(f'{label}: enter 1 to 200 complete rows.')
            datasets[key] = rows
        tables = evaluate(datasets)
        result = ''
        for title, headers, rows in tables:
            result += '<section><h2>'+escape(title)+'</h2><div class="scroll"><table><thead><tr>'+''.join('<th>'+escape(h)+'</th>' for h in headers)+'</tr></thead><tbody>'
            for row in rows:
                result += '<tr>'+''.join(render_cell(v) for v in row)+'</tr>'
            result += '</tbody></table></div>'+('' if rows else '<p>No items to show.</p>')+'</section>'
    except (ValueError, csv.Error) as e:
        result = '<section role="alert"><h2>Check your input</h2><p>'+escape(str(e))+'</p></section>'
    return Template((ROOT/'index.html').read_text(encoding='utf-8')).substitute(title=escape(TITLE),prompt=escape(PROMPT),fields=''.join(inputs),result=result)

class Handler(BaseHTTPRequestHandler):
    timeout = 10

    def respond(self, data, content_type):
        self.send_response(200)
        self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(len(data)))
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"default-src 'self'; style-src 'self'; form-action 'self'; frame-ancestors 'none'")
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlsplit(self.path).path
        if path=='/style.css':
            self.respond((ROOT/'style.css').read_bytes(),'text/css; charset=utf-8')
        elif path=='/':
            self.respond(render({}).encode('utf-8'),'text/html; charset=utf-8')
        else:
            self.send_error(404)

    def do_POST(self):
        if urlsplit(self.path).path!='/':
            return self.send_error(404)
        origin = self.headers.get('Origin')
        if origin is not None:
            parsed_origin = urlsplit(origin)
            host = self.headers.get('Host', '')
            if parsed_origin.scheme not in ('http', 'https') or not host or parsed_origin.netloc != host:
                return self.send_error(403)
        if 'Content-Length' not in self.headers:
            return self.send_error(411)
        try:
            size=int(self.headers['Content-Length'])
            if size < 0:
                return self.send_error(400)
            if size > 64000:
                return self.send_error(413)
            values=parse_qs(self.rfile.read(size).decode('utf-8'),keep_blank_values=True)
        except (ValueError,UnicodeError):
            return self.send_error(400)
        submitted={key:values[key][0] if key in values and values[key] else '' for key,_,_,_ in FIELDS}
        self.respond(render(submitted).encode('utf-8'),'text/html; charset=utf-8')

def create_server(port=8765):
    server = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    server.daemon_threads = True
    return server

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--port',type=int,default=8765)
    port=parser.parse_args().port
    server=create_server(port)
    print(f'{TITLE} is running at http://127.0.0.1:{port}. Press Ctrl+C to stop.',flush=True)
    server.serve_forever()
