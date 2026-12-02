"""Read existing camera slots; never open a camera or motor device.

Serve on Pi loopback and forward this port from the trusted gateway over SSH.
This service has no credentials and must never be exposed to the public internet.
"""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import struct
import time

MAX_BYTES = 2 * 1024 * 1024


def frame(folder, role, now=None):
    if role not in ('top', 'wrist'):
        raise ValueError('Unknown camera')
    with (Path(folder) / (role + '.frame')).open('rb') as stream:
        data = stream.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES or len(data) < 8 or data[:4] != b'CMD1':
        raise ValueError('Invalid camera slot')
    size = struct.unpack('<I', data[4:8])[0]
    if not 0 < size <= 16384 or 8 + size >= len(data):
        raise ValueError('Invalid camera metadata')
    meta = json.loads(data[8:8 + size])
    captured = float(meta['t_mono'])
    age = (time.monotonic() if now is None else now) - captured
    if not 0 <= age <= 5:
        raise ValueError('Camera frame is stale')
    # Raw USB MJPEG buffers may include zero alignment padding after the JPEG
    # end marker. Remove that transport padding, not image content. camd uses
    # atomic replacement, so no retries or stale-frame cache are necessary.
    jpeg = data[8 + size:].rstrip(b'\x00')
    if not jpeg.startswith(b'\xff\xd8') or not jpeg.endswith(b'\xff\xd9'):
        raise ValueError('Invalid JPEG')
    return jpeg, age


def handler(folder):
    class CameraHandler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            self.connection.settimeout(5)
            try:
                if self.path == '/health':
                    for role in ('top', 'wrist'):
                        frame(folder, role)
                    data, age, mime = b'{"healthy":true}', None, 'application/json'
                elif self.path in ('/top', '/wrist'):
                    data, age = frame(folder, self.path[1:])
                    mime = 'image/jpeg'
                else:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header('Content-Type', mime)
                self.send_header('Content-Length', str(len(data)))
                self.send_header('Cache-Control', 'no-store')
                self.send_header('X-Content-Type-Options', 'nosniff')
                if age is not None:
                    self.send_header('X-Frame-Age', str(round(age, 4)))
                    self.send_header('X-Frame-Age-Ms', str(round(age * 1000)))
                    self.send_header('X-Frame-Time-Known', '1')
                self.end_headers()
                self.wfile.write(data)
            except (OSError, ValueError, KeyError, TypeError, OverflowError):
                self.send_error(503, 'Camera unavailable')
    return CameraHandler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=9010)
    parser.add_argument('--slots', default='/dev/shm/so101_camd')
    args = parser.parse_args()
    server = ThreadingHTTPServer(('127.0.0.1', args.port), handler(args.slots))
    server.daemon_threads = True
    server.serve_forever()


if __name__ == '__main__':
    main()
