"""Central multi-arm runtime with database-independent control and delivery."""
import copy
from datetime import datetime, timezone
import hashlib
import secrets
import threading
import time
from pens import runtime
from pens.live_state import LiveState, LiveEvents
from pens.live_archive import Archive, PostgresSink


class LiveWorker(runtime.Worker):
    def __init__(self,config):
        super().__init__(config)
        self.archive_pens=self.pens
        self.archive=Archive(runtime.ROOT/'live-archive',PostgresSink(self.database))
        self.pens=LiveState(self.archive);self.event_writer=LiveEvents(self.pens)
        self.capabilities={};self.cap_lock=threading.Lock();self.scheduler_error=None

    def start_run(self,row):
        rid=str(row['id'])
        if row['manifest'].get('worker_host','protopi4')!='protopi4':raise ValueError('Live central worker requires central assignment')
        if row['manifest']['config'].get('database'):raise ValueError('Historical database tools are disabled in the live runtime')
        if rid not in self.pens.rows:self.pens.save(row)
        super().start_run(row)

    def mark_running(self,rid,minutes):return self.pens.mark_running(rid,minutes)
    def link_episode(self,receipt):self.archive.submit({'episode':receipt})
    def active(self,rid):return not self.archive.failure and super().active(rid)

    def control(self,request):
        rid=request.get('rid');action=request['action']
        if action=='health':return dict(available=True,archive=self.archive.status(),scheduler_error=self.scheduler_error)
        if rid not in self.pens.rows:
            if request.get('token'):raise PermissionError('Live session expired; reload and authenticate again')
            return {'available':False}
        if action=='issue':
            token=secrets.token_urlsafe(32)
            with self.cap_lock:self.capabilities[hashlib.sha256(token.encode()).hexdigest()]=dict(rid=rid,role=request['role'],actor=request['actor'],expires=time.monotonic()+6*3600)
            return dict(available=True,token=token)
        # The operator sidecar authenticates requests before issuing capabilities.
        # Subsequent live requests need no PostgreSQL session lookup.
        if not request.get('trusted_operator'):
            with self.cap_lock:cap=self.capabilities.get(hashlib.sha256(request.get('token','').encode()).hexdigest())
            if not cap or cap['rid']!=rid or time.monotonic()>=cap['expires']:raise PermissionError('Live session expired; sign in again')
            if action!='snapshot' and cap['role'] not in ('admin','editor','operator'):raise PermissionError('Read-only live session')
            actor=cap['actor']
        else:actor=request.get('actor','operator')
        if action=='snapshot':return dict(available=True,**self.pens.snapshot(rid),archive=self.archive.status())
        if action=='stop':
            self.pens.stop(rid,actor)
            threading.Thread(target=self.kill,args=(self.pens.run(rid)['manifest']['config'],rid),daemon=True).start()
        elif action=='controls':self.pens.change_controls(rid,request['body'],actor)
        elif action=='message':self.pens.send(rid,None,request['body'].get('recipient'),request['body']['text'])
        else:raise ValueError('Unknown live action')
        return dict(available=True,ok=True)

    def run(self):
        # Replay archive first. A restart never resumes motion or old provider turns.
        path=self.archive.root/'archive.jsonl';cursor=self.archive.root/'archive.cursor'
        deadline=time.monotonic()+120
        while path.exists() and path.stat().st_size>(int(cursor.read_text()) if cursor.exists() else 0):
            if time.monotonic()>deadline:raise RuntimeError('Archive recovery pending; refusing new motion')
            time.sleep(.2)
        for row in self.archive_pens.active_runs():
            if row['state'] in ('starting','running','stopping') and row['manifest'].get('worker_host','protopi4')=='protopi4':
                rid=str(row['id']);self.pens.save(row)
                self.kill(row['manifest']['config'],rid)
                self.pens.finish(rid,'failed','Worker restarted; fresh run required','run.failed')
        self.recovered=True
        try:
            while not self.stop_event.is_set():
                try:
                    if len(self.running_ids())<4:
                        with self.database.connect() as db:
                            db.execute("SET LOCAL statement_timeout='3s'");db.execute("SET LOCAL lock_timeout='1s'")
                            row=db.execute("UPDATE pen_runs SET state='starting' WHERE id=(SELECT id FROM pen_runs WHERE state='queued' AND coalesce(manifest->>'worker_host','protopi4')='protopi4' ORDER BY created_at LIMIT 1 FOR UPDATE SKIP LOCKED) RETURNING *").fetchone()
                        if row:
                            try:self.start_run(row)
                            except Exception as e:self.archive_pens.finish(str(row['id']),'failed',str(e),'run.failed')
                    self.scheduler_error=None
                except Exception as e:self.scheduler_error=type(e).__name__
                self.stop_event.wait(1)
        finally:
            self.stop_event.set()
            for rid in self.running_ids():self.kill(self.pens.run(rid)['manifest']['config'],rid)
            with self.runs_lock:threads=list(self.run_threads.values())
            for t in threads:t.join(timeout=30)
            self.archive.close();self.database.close()
