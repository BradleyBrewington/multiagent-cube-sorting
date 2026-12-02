"""Bounded reads. No hardware-control client or rental lifecycle imports."""
import http.client
import json
import socket
import sqlite3
import tempfile
import threading
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit


class ReadError(Exception):
    pass


class SourceHTTPError(ReadError):
    def __init__(self, status):
        self.status = status
        super().__init__('Source returned HTTP ' + str(status))


def get(url, headers=None, timeout=3, limit=8 * 1024 * 1024):
    parsed = urlsplit(url)
    if parsed.scheme != 'http' or parsed.username or parsed.password or parsed.fragment:
        raise ReadError('Invalid source')
    conn = http.client.HTTPConnection(parsed.hostname, parsed.port, timeout=timeout)
    timer = None
    try:
        conn.connect()
        sock = conn.sock
        def expire():
            try:
                sock.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            sock.close()
        timer = threading.Timer(timeout, expire)
        timer.daemon = True
        timer.start()
        conn.request('GET', parsed.path + ('?' + parsed.query if parsed.query else ''), headers=headers or {})
        with conn.getresponse() as response:
            data = response.read(limit + 1)
            if response.status != 200:
                raise SourceHTTPError(response.status)
            if len(data) > limit:
                raise ReadError('Source exceeds read limit')
            return data, dict((k.lower(), v) for k, v in response.getheaders())
    finally:
        if timer:
            timer.cancel()
        conn.close()


def get_json(url, headers=None, timeout=3):
    data, meta = get(url, headers, timeout)
    if 'application/json' not in meta.get('content-type', ''):
        raise ReadError('Source did not return JSON')
    return json.loads(data)


@contextmanager
def readonly(path):
    db = sqlite3.connect(Path(path).resolve().as_uri() + '?mode=ro', uri=True, timeout=.25)
    db.row_factory = sqlite3.Row
    db.execute('PRAGMA query_only=ON')
    try:
        yield db
    finally:
        db.close()


def bookings(path, arms=False):
    # WAL readers sometimes need to create shared-memory files beside a database.
    # Use a verified stable private copy so even those writes cannot touch rentals.
    with stable_database(path) as copied, readonly(copied) as db:
        if arms:
            stations = [dict(r) for r in db.execute('SELECT id,operator_ready,healthy,heartbeat FROM stations')]
            sessions = [dict(r) for r in db.execute("SELECT id,invite_id AS owner,arm_id,state,created,fingerprint FROM sessions WHERE state!='ended'")]
            # Releases/media closures may remain after a session is marked ended.
            pending = [r[0] for r in db.execute("SELECT key FROM settings WHERE key LIKE 'release:%' OR key LIKE 'media:%'")]
            closing_ids = [k.split(':', 1)[1] for k in pending]
            for sid in closing_ids:
                row = db.execute('SELECT id,invite_id AS owner,arm_id,state,created,fingerprint FROM sessions WHERE id=?', (sid,)).fetchone()
                if row and row['state'] == 'ended':
                    sessions.append(dict(row) | {'state': 'ending'})
            return {'stations': stations, 'sessions': sessions}
        return {'sessions': [dict(r) for r in db.execute("SELECT id,owner,state,created,fingerprint FROM sessions WHERE state!='ended'")]}


@contextmanager
def stable_database(path):
    path = Path(path)
    if not path.is_file():
        raise sqlite3.OperationalError('Database unavailable')
    files = [path, Path(str(path) + '-wal'), Path(str(path) + '-journal')]
    def versions():
        result = []
        for p in files:
            try:
                s = p.stat()
                result.append((s.st_ino, s.st_size, s.st_mtime_ns, s.st_ctime_ns))
            except FileNotFoundError:
                result.append(None)
        return result
    with tempfile.TemporaryDirectory(prefix='armfarm-ops-') as folder:
        target = Path(folder) / 'snapshot.sqlite3'
        for _ in range(3):
            before = versions()
            if before[0] is None or before[2] is not None:
                continue  # A rollback journal may represent an unfinished transaction.
            blobs = []
            try:
                for p, version in zip(files[:2], before[:2]):
                    if version is None:
                        blobs.append(None)
                    else:
                        with p.open('rb') as f:
                            data = f.read(32 * 1024 * 1024 + 1)
                        if len(data) > 32 * 1024 * 1024:
                            raise ReadError('Database exceeds observer copy limit')
                        blobs.append(data)
            except FileNotFoundError:
                continue
            if before != versions():
                continue
            target.write_bytes(blobs[0])
            if blobs[1] is not None:
                Path(str(target) + '-wal').write_bytes(blobs[1])
            yield target
            return
        raise ReadError('Database changed while sampling; retry next poll')
