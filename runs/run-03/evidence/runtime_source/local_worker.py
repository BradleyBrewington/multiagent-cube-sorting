"""One arm's runtime, with local durable events and a renewable coordinator lease."""
import base64
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import threading
import time
from pens import runtime
from pens.local_store import LocalStore, LocalEvents
from pens.model import identifier, validate

TERMINAL=('completed','failed','stopped')
LEASE_SECONDS=30
CONFIG=Path('/etc/armfarm-pen-worker.json')


class LocalWorker(runtime.Worker):
    def __init__(self,config):
        runtime.ROOT.mkdir(parents=True,exist_ok=True)
        local=LocalStore(runtime.ROOT/'worker.sqlite3')
        super().__init__({'_database':local,'_pens':local,'_event_writer':LocalEvents(local),'worker_host':config['arm']})
        self.config=config;self.leases={};self.admission=threading.RLock();self.resource_error=None;self.expired=set()
        for rid,row in list(local.rows.items()):
            if row['state'] not in TERMINAL:
                self.kill(row['manifest']['config'],rid)
                local.finish(rid,'failed','Pi worker restarted; fresh run required','run.failed')
        self.recovered=True
    def mark_running(self,rid,minutes):return self.pens.mark_running(rid,minutes)
    def link_episode(self,receipt):pass # Durable episode events are linked by the coordinator.
    def active(self,rid):
        if self.resource_error or time.monotonic()>=self.leases.get(rid,0):
            self.expire(rid,self.resource_error or 'Coordinator lease expired')
            return False
        return super().active(rid)
    def expire(self,rid,reason):
        with self.admission:
            if rid in self.expired or self.pens.rows[rid]['state'] in TERMINAL:return
            self.expired.add(rid)
            self.pens.event(rid,None,'run.stop_requested',{'reason':reason})
            self.pens.controls(rid,self.pens.rows[rid]['controls'],stop=True)
    def tool(self,token,name,args):
        if name=='database':raise PermissionError('Shared history is not enabled on arm-local workers')
        return super().tool(token,name,args)
    def control(self,request):
        action=request['action']
        if action=='health':
            return dict(ready=self.recovered and not self.event_writer.failure and not self.resource_error,arm=self.worker_host,
                        run_ids=self.running_ids(),host=runtime.host_sample(),lease_seconds=LEASE_SECONDS,
                        motion_enabled=self.config.get('motion_enabled',False),resource_error=self.resource_error)
        rid=identifier(request['rid'])
        if action=='start':
            with self.admission:
                if self.event_writer.failure or self.resource_error:raise RuntimeError('Worker persistence or resource check failed')
                row=request['row'];config=validate(row['manifest']['config'])
                if str(row['id'])!=rid or row['manifest'].get('worker_host')!=self.worker_host:
                    raise ValueError('Worker assignment mismatch')
                if config['arms'] not in ([],[self.worker_host]):raise ValueError('Only this worker arm may be assigned')
                if config['database']:raise ValueError('Shared history is not supported by arm-local workers yet')
                if config['motion'] and not self.config.get('motion_enabled',False):raise PermissionError('Physical trials are not enabled on this worker')
                if config.get('campaign') and config.get('preparation',{}).get('worker_host')!=self.worker_host:
                    raise ValueError('Campaign needs a new arm-local protocol; existing central trials cannot be mixed')
                if rid in self.pens.rows:
                    if self.pens.rows[rid]['manifest']!=row['manifest']:raise ValueError('Immutable run manifest changed')
                    return {'accepted':True,'existing':True}
                if self.running_ids():raise RuntimeError('This Pi already owns an active pen')
                row=dict(row,state='starting',started_at=None,deadline=None,finished_at=None)
                self.pens.save(row);self.leases[rid]=time.monotonic()+LEASE_SECONDS
                self.start_run(row)
                return {'accepted':True}
        if rid not in self.pens.rows:raise ValueError('Unknown local run')
        if action=='control':
            # Refresh only a live lease. Expiry is irreversible, even if upload was delayed.
            if time.monotonic()>=self.leases.get(rid,0):
                self.expire(rid,'Coordinator lease expired')
                return {'lease_expired':True}
            self.pens.controls(rid,request['controls'],request.get('stop',False),request.get('messages',[]))
            self.leases[rid]=time.monotonic()+LEASE_SECONDS
            return {'lease_expired':False}
        if action=='poll':
            events=self.pens.batch(rid,int(request.get('after',0)))
            images=[]
            for e in events:
                data=e['data'];sha=data.get('result',{}).get('image_sha256') if isinstance(data.get('result'),dict) else None
                if sha:
                    p=runtime.ROOT/rid/identifier(e['aid'])/'workspace'/(identifier(data['operation'])+'.jpg')
                    # Runtime saves just after its event commit. Retry this batch if that race is observed.
                    images.append(dict(agent=e['aid'],operation=data['operation'],sha256=sha,data=base64.b64encode(p.read_bytes()).decode()))
            return dict(row=self.pens.run(rid),events=events,images=images,more=len(events)==64)
        raise ValueError('Unknown control action')
    def watchdog(self):
        cancelled=set()
        while not self.stop_event.wait(.25):
            host=runtime.host_sample()
            self.resource_error=('Low local disk space' if host['disk_free_bytes']<512*1024**2 else
                'Low available memory' if host['memory_bytes']['MemAvailable']<256*1024**2 else None)
            for rid in self.running_ids():
                if rid not in cancelled and (self.resource_error or time.monotonic()>=self.leases.get(rid,0)):
                    cancelled.add(rid)
                    self.expire(rid,self.resource_error or 'Coordinator lease expired')
                    self.kill(self.pens.rows[rid]['manifest']['config'],rid)


def local_remote(arm,request,timeout=150):
    if arm!=json.loads(CONFIG.read_text())['arm']:raise PermissionError('Cross-arm access denied')
    p=subprocess.run(['sudo','-n','/opt/armfarm/venv/bin/python','/opt/armfarm/pens/station.py'],
        input=json.dumps(request)+'\n',text=True,capture_output=True,timeout=timeout)
    result=json.loads(p.stdout)
    if not result.get('ok'):raise RuntimeError(result.get('error','Local station failed'))
    return result['result']


def main():
    config=json.loads(CONFIG.read_text());runtime.remote=local_remote
    worker=LocalWorker(config)
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):pass
        def do_POST(self):
            try:
                size=int(self.headers.get('Content-Length','0'))
                if not 0<size<=2000000:raise ValueError('Invalid request size')
                request=json.loads(self.rfile.read(size))
                if self.path=='/control':
                    import hmac
                    if not hmac.compare_digest(self.headers.get('Authorization',''),config['secret']):raise PermissionError('Unauthorized coordinator')
                    result=worker.control(request)
                elif self.path=='/tool':
                    result=worker.tool(self.headers.get('Authorization','').removeprefix('Bearer '),request['name'],request.get('arguments',{}))
                else:raise ValueError('Unknown endpoint')
                response={'ok':True,'result':result} if self.path=='/control' else result
            except Exception as e:
                response={'ok':False,'error':str(e)} if self.path=='/control' else {'isError':True,'content':[{'type':'text','text':str(e)}]}
            data=json.dumps(response,default=str).encode()
            self.send_response(200);self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    server=ThreadingHTTPServer(('127.0.0.1',8097),Handler);server.daemon_threads=True
    threading.Thread(target=server.serve_forever,daemon=True).start()
    threading.Thread(target=worker.watchdog,daemon=True).start()
    def stop(*_):
        for rid in worker.running_ids():worker.expire(rid,'Worker service stopped')
        worker.stop_event.set()
    signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
    worker.stop_event.wait()
    for rid in worker.running_ids():worker.kill(worker.pens.rows[rid]['manifest']['config'],rid)
    with worker.runs_lock:threads=list(worker.run_threads.values())
    for t in threads:t.join()
    worker.event_writer.close();worker.database.close()


def client():
    """Forced-command SSH entry point; agents cannot access this credential file."""
    import urllib.request
    config=json.loads(CONFIG.read_text())
    body=sys.stdin.buffer.readline(2000001)
    req=urllib.request.Request('http://127.0.0.1:8097/control',body,{'Authorization':config['secret'],'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=15) as response:sys.stdout.buffer.write(response.read())


if __name__=='__main__':
    if '--client' in sys.argv:client()
    else:main()
