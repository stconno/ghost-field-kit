"""Independent local developer server. Never reads the Master Pi configuration."""
import argparse
import json
import socket
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, build_opener, ProxyHandler

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
from build import build
from tempfile import TemporaryDirectory
import subprocess


def position(report):
    """Translate a gpsd TPV record into the fields consumed by the dashboard."""
    if report.get('class') != 'TPV' or report.get('mode', 0) < 2:
        return {'fix': False}
    lat, lon = report.get('lat'), report.get('lon')
    if not all(type(v) in (float, int) for v in (lat, lon)):
        return {'fix': False}
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return {'fix': False}
    result = dict(fix=True, lat=lat, lon=lon)
    for src, dest, factor in [('speed', 'speed_mph', 2.236936), ('altMSL', 'alt_ft', 3.28084)]:
        if type(report.get(src)) in (float, int):
            result[dest] = round(report[src] * factor, 1)
    return result


def gps():
    with socket.create_connection(('127.0.0.1', 2947), timeout=1.5) as sock:
        sock.sendall(b'?WATCH={"enable":true,"json":true};\n')
        with sock.makefile('rb') as stream:
            for _ in range(12):
                line = stream.readline(65536)
                if not line:
                    break
                row = json.loads(line)
                if row.get('class') == 'TPV':
                    return position(row)
    return {'fix': False}


def model(path, payload=None):
    url = 'http://127.0.0.1:8081' + path
    data = None if payload is None else json.dumps(payload).encode()
    req = Request(url, data=data, headers={'Content-Type': 'application/json'})
    with build_opener(ProxyHandler({})).open(req, timeout=2 if data is None else 165) as reply:
        return json.load(reply)


def answer(text, live):
    if not live:
        return '[Demo only] Message received locally. No model or hardware is connected.'
    data = model('/v1/chat/completions', {
        'model': 'ghost-qwen', 'messages': [{'role': 'user', 'content': text}],
        'max_tokens': 256, 'stream': False})
    return data['choices'][0]['message']['content']


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # Avoid logging user data.

    def send_data(self, data, status=200, kind='application/json'):
        body = data if isinstance(data, bytes) else json.dumps(data, allow_nan=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(body)

    def allowed(self):
        expected = '127.0.0.1:' + str(self.server.server_port)
        return (self.headers.get('Host') == expected and
                self.headers.get('Origin', 'http://' + expected) == 'http://' + expected)

    def do_GET(self):
        if not self.allowed():
            return self.send_error(403)
        if self.path in ('/', '/matrix'):
            return self.send_data(self.server.page, kind='text/html; charset=utf-8')
        if self.path == '/health':
            ok = True
            if self.server.live:
                try:
                    ok = model('/health').get('status') == 'ok'
                except (OSError, ValueError, AttributeError):
                    ok = False
            return self.send_data(dict(service='ghost-api', status='ok' if ok else 'limited',
                memory='off', knowledge='off', mode='local model' if self.server.live else 'demo'))
        if self.path == '/api/gps':
            try:
                return self.send_data(gps() if self.server.gpsd else {'fix': False})
            except (OSError, ValueError, AttributeError, TypeError):
                return self.send_data({'fix': False})
        self.send_error(404)

    def do_POST(self):
        if not self.allowed():
            return self.send_error(403)
        if self.path != '/chat':
            return self.send_error(404)
        try:
            size = int(self.headers.get('Content-Length', 0))
            if self.headers.get_content_type() != 'application/json' or not 0 < size <= 16384:
                raise ValueError
            msg = json.loads(self.rfile.read(size))['message']
            if not isinstance(msg, str) or not msg.strip():
                raise ValueError
        except (ValueError, KeyError, TypeError):
            return self.send_data({'error': 'Invalid message'}, 400)
        try:
            self.send_data({'reply': answer(msg, self.server.live)})
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            self.send_data({'error': 'Model unavailable'}, 503)


def create_server(page, port=5099, live=False, gpsd=False):
    srv = ThreadingHTTPServer(('127.0.0.1', port), Handler)
    srv.live, srv.gpsd = live, gpsd
    label = ('LOCAL MODEL' if live else 'DEMO CHAT') + (' · GPSD' if gpsd else ' · NO GPS')
    srv.page = page.replace(b'OFFLINE PREVIEW', label.encode()).replace(
        b'GHOST API CONNECTED', (label + ' / API CONNECTED').encode())
    return srv


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', action='store_true', help='Use local llama-server on port 8081')
    parser.add_argument('--gpsd', action='store_true', help='Read local gpsd on port 2947')
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        app = build(Path(folder) / 'Ghost-Link.pyz')
        dest = Path(folder) / 'preview'
        subprocess.run([sys.executable, str(app), 'preview', str(dest)], check=True)
        with create_server((dest / 'matrix.html').read_bytes(), live=args.model, gpsd=args.gpsd) as server:
            print('Open http://127.0.0.1:5099/matrix', flush=True)
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
