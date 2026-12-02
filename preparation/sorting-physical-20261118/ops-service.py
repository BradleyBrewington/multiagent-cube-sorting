"""Account-authenticated read-only dashboard; aliases write only ops-owned state."""
import argparse
import json
import re
import threading
import time
from http.cookies import SimpleCookie, CookieError
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
from .collector import configured
from .io import get_json, ReadError, SourceHTTPError
from .model import build

STATIC = Path(__file__).with_name('static')


class Unauthorized(Exception):
    pass


class Forbidden(Exception):
    pass


class AuthUnavailable(Exception):
    pass


class Auth:
    def __init__(self, url):
        self.url = url

    def principal(self, headers):
        raw = headers.get('Cookie', '')
        if len(raw) > 8192:
            raise Unauthorized()
        try:
            cookies = SimpleCookie(raw)
            forwarded = []
            for name in ('armfarm_session','__Host-armfarm-account','__Host-rental'):
                if name not in cookies: continue
                if sum(part.strip().split('=',1)[0]==name for part in raw.split(';')) != 1:
                    raise Unauthorized()
                token = cookies[name].value
                pattern = '[A-Za-z0-9_-]{20,256}' if name == 'armfarm_session' else '[A-Za-z0-9_-]{43}'
                if not re.fullmatch(pattern,token): raise Unauthorized()
                forwarded.append(name+'='+token)
        except (CookieError, KeyError):
            raise Unauthorized() from None
        if not forwarded: raise Unauthorized()
        try:
            # The dashboard validates Google sessions and explicit account links.
            # No public Authorization or user-supplied identity headers are forwarded.
            principal = get_json(self.url + '/api/me', {'Cookie': '; '.join(forwarded)}, timeout=5)
        except SourceHTTPError as exc:
            if exc.status == 401:
                raise Unauthorized() from None
            if exc.status == 403:
                raise Forbidden() from None
            raise AuthUnavailable() from None
        except Exception:
            raise AuthUnavailable() from None
        if not isinstance(principal, dict) or not principal.get('role'):
            raise AuthUnavailable()
        if principal.get('enabled') is False or principal.get('must_change_password') or principal.get('role') not in ('admin', 'editor', 'operator'):
            raise Forbidden()
        return {k: principal.get(k) for k in ('id', 'username', 'role')}


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 32

    def __init__(self, address, collector, auth):
        super().__init__(address, Handler)
        self.collector, self.auth = collector, auth
        self.slots = threading.BoundedSemaphore(32)

    def process_request(self, request, client_address):
        if not self.slots.acquire(False):
            request.close()
            return
        try:
            super().process_request(request, client_address)
        except Exception:
            self.slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()


class Handler(BaseHTTPRequestHandler):
    server_version = 'ArmFarmOps'

    def setup(self):
        super().setup()
        self.connection.settimeout(8)

    def log_message(self, *_):
        pass

    def send(self, status, data, mime='application/json', extra=None):
        raw = data if isinstance(data, bytes) else json.dumps(data, allow_nan=False).encode()
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'same-origin')
        self.send_header('Content-Security-Policy', "default-src 'self'; img-src 'self' blob:; style-src 'self'; script-src 'self'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        for key, value in (extra or {}).items():
            self.send_header(key, str(value))
        self.end_headers()
        try:
            self.wfile.write(raw)
        except (OSError, TimeoutError):
            pass

    def run_request(self):
        path = urlsplit(self.path).path
        try:
            body_bytes = b''
            if self.command in ('POST', 'PUT', 'DELETE'):
                if self.headers.get('Transfer-Encoding') or len(self.headers.get_all('Content-Length', [])) > 1:
                    raise ValueError('Invalid request')
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 <= length <= 1024:
                    raise ValueError('Invalid request size')
                body_bytes = self.rfile.read(length)
            files = {'/ops/': ('index.html', 'text/html; charset=utf-8'),
                     '/ops/app.js': ('app.js', 'application/javascript'), '/ops/style.css': ('style.css', 'text/css')}
            if self.command == 'GET' and path in files:
                name, mime = files[path]
                return self.send(200, (STATIC / name).read_bytes(), mime)
            if not path.startswith('/ops/api/'):
                return self.send(404, {'error': 'Not found'})
            principal = self.server.auth.principal(self.headers)
            collector = self.server.collector
            if self.command == 'GET' and path == '/ops/api/state':
                sources, labels, events = collector.snapshot()
                data = build(sources, labels, events, collector.config)
                data['operator'] = principal
                return self.send(200, data)
            if self.command == 'GET' and path.startswith('/ops/api/frame/'):
                key = path.removeprefix('/ops/api/frame/')
                if key not in collector.config.get('cameras', {}):
                    return self.send(404, {'error': 'Unknown camera'})
                with collector.lock:
                    frame = collector.frames.get(key)
                    if not frame or time.time() - frame['received'] > 12:
                        return self.send(503, {'error': 'No recent preview'})
                    # Cached images require fresh source metadata too; stalled cameras cannot stay green.
                    sources, labels, events = collector.snapshot()
                    cameras = [cam for r in build(sources, labels, events, collector.config)['resources'] for cam in r['cameras']]
                    cam = next((x for x in cameras if x['id'] == key), None)
                    if not cam or cam['state'] != 'live':
                        return self.send(503, {'error': 'Source is not reporting fresh frames'})
                return self.send(200, frame['data'], 'image/jpeg', {'X-Ops-Received-At': frame['received']})
            if self.command == 'POST' and path == '/ops/api/alias':
                origin = self.headers.get('Origin')
                if origin not in collector.config['origins'] or urlsplit(origin).netloc != self.headers.get('Host') or self.headers.get('X-Ops-Request') != '1':
                    raise Forbidden()
                if self.headers.get('Transfer-Encoding') or len(self.headers.get_all('Content-Length', [])) != 1 or self.headers.get('Content-Type') != 'application/json':
                    raise ValueError('Invalid request')
                length = int(self.headers.get('Content-Length', '0'))
                if not 0 < length <= 1024:
                    raise ValueError('Invalid request size')
                body = json.loads(body_bytes)
                collector.label(body.get('identity'), body.get('label'), principal['username'])
                return self.send(200, {'ok': True})
            return self.send(405, {'error': 'Monitoring exposes no equipment controls'})
        except Unauthorized:
            self.send(401, {'error': 'Sign in with your linked Google account or ArmFarm dashboard account.'})
        except Forbidden:
            self.send(403, {'error': 'An account with arm control or administrator access is required.'})
        except AuthUnavailable:
            self.send(503, {'error': 'Account service temporarily unavailable. Retrying automatically.',
                            'code': 'auth_unavailable'}, extra={'Retry-After': '5'})
        except (ValueError, TypeError, KeyError):
            self.send(400, {'error': 'Invalid request'})
        except Exception:
            self.send(503, {'error': 'Operations data temporarily unavailable'})

    do_GET = run_request
    do_POST = run_request
    do_DELETE = run_request
    do_PUT = run_request


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--config', required=True)
    parser.add_argument('--port', type=int, default=8104)
    args = parser.parse_args()
    config = json.loads(Path(args.config).read_text())
    collector = configured(config)
    collector.start()
    server = Server(('127.0.0.1', args.port), collector, Auth(config['fleet_url']))
    try:
        server.serve_forever()
    finally:
        collector.stop()
        server.server_close()


if __name__ == '__main__':
    main()
