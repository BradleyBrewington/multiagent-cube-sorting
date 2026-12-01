"""Authenticated loopback link from the dashboard to live control."""
import json
from pathlib import Path
import urllib.request
from pens.live_read_cache import SnapshotCache

KEY=Path('/var/lib/armfarm-server/pens/live-control.key')
_snapshots=SnapshotCache()


def dashboard_request(body,timeout=4):
    if body.get('action')=='snapshot':
        return _snapshots.get(body,lambda payload:request(payload,timeout))
    try:return request(body,timeout)
    finally:
        if body.get('rid'):_snapshots.invalidate(body['rid'])


def request(body,timeout=4):
    req=urllib.request.Request('http://127.0.0.1:8097/control',json.dumps(body).encode(),
        {'Authorization':'Bearer '+KEY.read_text().strip(),'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=timeout) as response:value=json.load(response)
    if not value.get('ok'):raise PermissionError(value.get('error','Live request failed'))
    return value['result']
