"""Arm-local durable runtime state. SQLite WAL is uploaded, never discarded on ack."""
from datetime import datetime, timedelta, timezone
import copy
import json
import sqlite3
import threading
import uuid
from pens.event_writer import EventWriter
from pens.model import permitted


def now(): return datetime.now(timezone.utc).isoformat()


class LocalStore:
    def __init__(self,path):
        self.lock=threading.RLock()
        self.db=sqlite3.connect(path,check_same_thread=False)
        self.db.row_factory=sqlite3.Row
        self.db.execute('PRAGMA journal_mode=WAL')
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.executescript('''
          CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, body TEXT NOT NULL);
          CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, eid TEXT UNIQUE NOT NULL,
            rid TEXT NOT NULL, body TEXT NOT NULL);
          CREATE INDEX IF NOT EXISTS events_run ON events(rid,seq);
          CREATE TABLE IF NOT EXISTS messages(id TEXT PRIMARY KEY,rid TEXT NOT NULL,
            sender TEXT,recipient TEXT NOT NULL,body TEXT NOT NULL,delivered INTEGER DEFAULT 0);
        ''')
        self.rows={r['id']:json.loads(r['body']) for r in self.db.execute('SELECT * FROM runs')}
    def close(self):
        with self.lock:self.db.close()
    def save(self,row):
        with self.lock,self.db:
            self.db.execute('INSERT OR REPLACE INTO runs VALUES(?,?)',(row['id'],json.dumps(row,default=str)))
            self.rows[row['id']]=copy.deepcopy(row)
    def run(self,rid):
        with self.lock:row=copy.deepcopy(self.rows[rid])
        for key in ('started_at','deadline','finished_at'):
            if row.get(key):row[key]=datetime.fromisoformat(row[key])
        return row
    def append(self,events):
        with self.lock,self.db:
            self.db.executemany('INSERT OR IGNORE INTO events(eid,rid,body) VALUES(?,?,?)',
                [(e['eid'],e['rid'],json.dumps(e)) for e in events])
    def batch(self,rid,after,limit=64):
        with self.lock:
            return [dict(seq=r['seq'],**json.loads(r['body'])) for r in self.db.execute(
                'SELECT seq,body FROM events WHERE rid=? AND seq>? ORDER BY seq LIMIT ?', (rid,after,limit))]
    def event(self,rid,aid,kind,data):
        self.append([dict(rid=rid,aid=aid,kind=kind,data=data,eid=str(uuid.uuid4()),occurred_at=now())])
    def finish(self,rid,state,error=None,kind='run.finished'):
        with self.lock,self.db:
            row=self.rows[rid].copy();row.update(state=state,error=error,finished_at=now())
            # One transaction contains the terminal row and its audit receipt.
            self.db.execute('INSERT OR REPLACE INTO runs VALUES(?,?)',(rid,json.dumps(row)))
            e=dict(rid=rid,aid=None,kind=kind,data={'state':state,'error':error},eid=str(uuid.uuid4()),occurred_at=now())
            self.db.execute('INSERT INTO events(eid,rid,body) VALUES(?,?,?)',(e['eid'],rid,json.dumps(e)))
            self.rows[rid]=row
    def mark_running(self,rid,minutes):
        with self.lock:
            row=self.rows[rid].copy()
            if row['state']!='starting':return None
            start=datetime.now(timezone.utc)
            row.update(state='running',started_at=start.isoformat(),deadline=(start+timedelta(minutes=minutes)).isoformat())
            self.save(row);return {'id':rid}
    def controls(self,rid,controls,stop=False,messages=()):
        with self.lock,self.db:
            row=self.rows[rid].copy()
            if row['state'] not in ('starting','running','stopping'):return
            if row['controls']!=controls or (stop and row['state']!='stopping'):
                row['controls']=controls
                if stop:row['state']='stopping'
                self.db.execute('INSERT OR REPLACE INTO runs VALUES(?,?)',(rid,json.dumps(row)))
                self.rows[rid]=row
                for aid in controls['agents']:
                    if not permitted(controls,aid,'communication'):
                        self.db.execute('UPDATE messages SET delivered=2 WHERE rid=? AND (sender=? OR recipient=?) AND delivered=0',(rid,aid,aid))
            for m in messages:
                self.db.execute('INSERT OR IGNORE INTO messages(id,rid,sender,recipient,body) VALUES(?,?,?,?,?)',
                    (m['id'],rid,m.get('sender'),m['recipient'],m['body']))
    def send(self,rid,sender,recipient,text):
        if not isinstance(text,str) or not 0<len(text)<=8000:raise ValueError('Message must be 1–8000 characters')
        with self.lock,self.db:
            row=self.rows[rid]
            from pens.group_chat import is_group, post
            if is_group(row):
                data=post(row,sender,text)
                for delivery in data['deliveries']:
                    self.db.execute('INSERT INTO messages(id,rid,sender,recipient,body) VALUES(?,?,?,?,?)',
                        (delivery['id'],rid,sender,delivery['recipient'],text))
                e=dict(rid=rid,aid=sender,kind='board.posted',data=data,eid=data['id'],occurred_at=now())
                self.db.execute('INSERT INTO events(eid,rid,body) VALUES(?,?,?)',(e['eid'],rid,json.dumps(e)))
                return data['id']
            if row['state']!='running':raise PermissionError('Run stopped')
            if recipient not in row['controls']['agents']:raise ValueError('Unknown recipient')
            if not permitted(row['controls'],sender,'communication') or not permitted(row['controls'],recipient,'communication'):
                raise PermissionError('Communication is off')
            mid=str(uuid.uuid4());eid=str(uuid.uuid4())
            self.db.execute('INSERT INTO messages(id,rid,sender,recipient,body) VALUES(?,?,?,?,?)',(mid,rid,sender,recipient,text))
            e=dict(rid=rid,aid=sender,kind='message.sent',data=dict(id=mid,recipient=recipient,text=text),eid=eid,occurred_at=now())
            self.db.execute('INSERT INTO events(eid,rid,body) VALUES(?,?,?)',(eid,rid,json.dumps(e)))
            return mid
    def receive(self,rid,aid,limit=1):
        with self.lock,self.db:
            if not permitted(self.rows[rid]['controls'],aid,'communication'):return []
            rows=self.db.execute('SELECT * FROM messages WHERE rid=? AND recipient=? AND delivered=0 ORDER BY rowid LIMIT ?', (rid,aid,max(1,min(limit,30)))).fetchall()
            result=[]
            for m in rows:
                self.db.execute('UPDATE messages SET delivered=1 WHERE id=?',(m['id'],))
                data=dict(id=m['id'],sender=m['sender'] or 'operator',text=m['body']);result.append(data)
                e=dict(rid=rid,aid=aid,kind='message.delivered',data=data,eid=str(uuid.uuid4()),occurred_at=now())
                self.db.execute('INSERT INTO events(eid,rid,body) VALUES(?,?,?)',(e['eid'],rid,json.dumps(e)))
            return result


class LocalEvents(EventWriter):
    def _commit(self,events):self.store.append(events)
