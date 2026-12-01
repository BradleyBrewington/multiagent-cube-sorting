"""Bounded asynchronous journal and idempotent PostgreSQL projection.

Robot operation receipts remain durable on their Pis. This queue does not claim
durability until the journal fsync completes; its backlog is exposed to operators.
Database upload can stall without blocking the journal or any live caller.
"""
from collections import deque
import json
import os
from pathlib import Path
import threading
import time


class Archive:
    def __init__(self,root,sink,limit=128*1024*1024):
        self.root=Path(root);self.root.mkdir(parents=True,exist_ok=True)
        # A crash can leave a partial final write. Preserve it separately and
        # resume only at the last complete JSONL boundary.
        path=self.root/'archive.jsonl'
        if path.exists():
            with path.open('rb+') as f:
                data=f.read()
                if data and not data.endswith(b'\n'):
                    boundary=data.rfind(b'\n')+1
                    (self.root/('interrupted-tail-'+str(time.time_ns())+'.bin')).write_bytes(data[boundary:])
                    f.truncate(boundary)
        self.sink=sink;self.limit=limit;self.queue=deque();self.bytes=0;self.lock=threading.Condition()
        self.closed=False;self.failure=None;self.upload_error=None;self.journaled=0;self.uploaded=0
        self.durable_bytes=path.stat().st_size if path.exists() else 0
        cursor=self.root/'archive.cursor'
        if cursor.exists() and int(cursor.read_text())>self.durable_bytes:raise RuntimeError('Archive cursor exceeds durable journal; inspection required')
        self.journal_thread=threading.Thread(target=self.journal,daemon=True);self.journal_thread.start()
        self.upload_thread=threading.Thread(target=self.upload,daemon=True);self.upload_thread.start()

    def submit(self,value):
        raw=(json.dumps(value,default=str,separators=(',',':'))+'\n').encode()
        with self.lock:
            if self.failure:raise RuntimeError('Archive buffer unavailable') from self.failure
            if self.closed:raise RuntimeError('Archive is closed')
            if self.bytes+len(raw)>self.limit:
                self.failure=RuntimeError('Archive memory limit exceeded; stop run before losing evidence')
                raise self.failure
            self.queue.append(raw);self.bytes+=len(raw);self.lock.notify_all()

    def status(self):
        with self.lock:return dict(buffered_bytes=self.bytes,journaled_records=self.journaled,uploaded_records=self.uploaded,upload_error=self.upload_error,journal_error=str(self.failure) if self.failure else None)

    def journal(self):
        path=self.root/'archive.jsonl'
        try:
            with path.open('ab',buffering=0) as f:
                while True:
                    with self.lock:
                        self.lock.wait_for(lambda:self.queue or self.closed)
                        if not self.queue:return
                        batch=list(self.queue)[:128]
                    f.write(b''.join(batch));os.fsync(f.fileno())
                    with self.lock:
                        for raw in batch:self.queue.popleft();self.bytes-=len(raw)
                        self.journaled+=len(batch)
                        self.durable_bytes=f.tell()
        except Exception as e:self.failure=e

    def upload(self):
        path=self.root/'archive.jsonl';cursor_path=self.root/'archive.cursor'
        offset=int(cursor_path.read_text()) if cursor_path.exists() else 0
        while not self.closed or self.queue:
            try:
                if not path.exists():time.sleep(.2);continue
                with path.open('rb') as f:
                    f.seek(offset);batch=[]
                    with self.lock:durable=self.durable_bytes
                    for _ in range(64):
                        line=f.readline()
                        if not line.endswith(b'\n') or f.tell()>durable:break
                        batch.append(json.loads(line));end=f.tell()
                if not batch:time.sleep(.2);continue
                self.sink(batch)
                temp=cursor_path.with_suffix('.tmp')
                with temp.open('w') as f:f.write(str(end));f.flush();os.fsync(f.fileno())
                temp.replace(cursor_path);offset=end;self.uploaded+=len(batch);self.upload_error=None
            except Exception as e:
                self.upload_error=type(e).__name__+': '+str(e)[:200];time.sleep(1)

    def close(self):
        with self.lock:self.closed=True;self.lock.notify_all()
        self.journal_thread.join(timeout=10);self.upload_thread.join(timeout=3)


class PostgresSink:
    def __init__(self,store):self.store=store
    def __call__(self,batch):
        from psycopg.types.json import Jsonb
        from storage.provenance import link
        episodes=[]
        with self.store.connect() as db:
            db.execute("SET LOCAL statement_timeout='3s'");db.execute("SET LOCAL lock_timeout='1s'")
            for item in batch:
                if 'row' in item:
                    r=item['row']
                    db.execute('UPDATE pen_runs SET state=%s,controls=%s,started_at=%s,deadline=%s,finished_at=%s,error=%s WHERE id=%s',
                        (r['state'],Jsonb(r['controls']),r.get('started_at'),r.get('deadline'),r.get('finished_at'),r.get('error'),r['id']))
                for e in item.get('events',[]):
                    d=e['data'];kind=e['kind'];at=e['occurred_at'];rid=e['rid']
                    db.execute('INSERT INTO pen_events(event_id,run_id,agent_id,type,data,occurred_at) VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT(event_id) DO NOTHING',
                        (e['eid'],rid,e['aid'],kind,Jsonb(d),at))
                    if kind in ('board.posted','message.sent'):
                        deliveries=d['deliveries'] if kind=='board.posted' else [dict(id=d['id'],recipient=d['recipient'])]
                        for m in deliveries:db.execute('INSERT INTO pen_messages(id,run_id,sender,recipient,body,created_at) VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT(id) DO NOTHING',
                            (m['id'],rid,e['aid'],m['recipient'],d['text'],at))
                    elif kind=='message.delivered':db.execute('UPDATE pen_messages SET delivered_at=%s WHERE id=%s AND run_id=%s',(at,d['id'],rid))
                    elif kind=='controls.changed':
                        from pens.model import permitted
                        for aid in d['controls']['agents']:
                            if not permitted(d['controls'],aid,'communication'):db.execute('UPDATE pen_messages SET cancelled_at=%s WHERE run_id=%s AND (recipient=%s OR sender=%s) AND delivered_at IS NULL AND cancelled_at IS NULL',(at,rid,aid,aid))
                    elif kind.startswith('episode.'):episodes.append(d)
                if 'episode' in item:episodes.append(item['episode'])
        # Idempotent derived links; a failure replays the already committed batch.
        for receipt in episodes:link(self.store,receipt)
