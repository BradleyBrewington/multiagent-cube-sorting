"""Live run state and group delivery; no database or filesystem calls."""
import copy
from datetime import datetime, timedelta, timezone
import threading
import uuid
from pens.model import permitted
from pens.group_chat import is_group, post


def now(): return datetime.now(timezone.utc)


class LiveState:
    def __init__(self, archive):
        self.archive=archive;self.lock=threading.RLock();self.rows={};self.records={};self.messages={};self.seq=0

    def save(self,row):
        row=copy.deepcopy(row);row['id']=str(row['id'])
        with self.lock:
            self.rows[row['id']]=row;self.records[row['id']]=[];self.messages[row['id']]=[]
            self.archive.submit({'row':row})

    def run(self,rid):
        with self.lock:return copy.deepcopy(self.rows[str(rid)])

    def append(self,events):
        with self.lock:
            self.archive.submit({'events':events})
            for e in events:
                self.seq+=1
                self.records[e['rid']].append(dict(id=self.seq,event_id=e['eid'],run_id=e['rid'],agent_id=e['aid'],type=e['kind'],data=copy.deepcopy(e['data']),occurred_at=e['occurred_at']))

    def event(self,rid,aid,kind,data):
        self.append([dict(rid=str(rid),aid=aid,kind=kind,data=data,eid=str(uuid.uuid4()),occurred_at=now().isoformat())])

    def mark_running(self,rid,minutes):
        with self.lock:
            row=self.rows[rid]
            if row['state']!='starting':return None
            start=now();row.update(state='running',started_at=start,deadline=start+timedelta(minutes=minutes))
            self.archive.submit({'row':copy.deepcopy(row)});return {'id':rid}

    def finish(self,rid,state,error=None,kind='run.finished'):
        with self.lock:
            row=self.rows[rid];row.update(state=state,error=error,finished_at=now())
            self.archive.submit({'row':copy.deepcopy(row)})
            self.event(rid,None,kind,{'state':state,'error':error})

    def stop(self,rid,actor):
        with self.lock:
            row=self.rows[rid]
            if row['state'] in ('queued','starting','running'):row['state']='stopping'
            # Stop takes effect even if the archive queue has exhausted its bound.
            try:
                self.archive.submit({'row':copy.deepcopy(row)})
                self.event(rid,None,'run.stop_requested',{'actor':actor})
            except RuntimeError:pass

    def change_controls(self,rid,value,actor):
        with self.lock:
            r=self.rows[rid]
            if r['state'] not in ('queued','starting','running'):raise ValueError('Run is not active')
            if set(value)!={'communication','database','agents'}:raise ValueError('Invalid controls')
            if set(value['agents'])!={a['id'] for a in r['manifest']['config']['agents']}:raise ValueError('Unknown agent')
            if any(type(value[k]) is not bool for k in ('communication','database')):raise ValueError('Invalid toggle')
            for member in value['agents'].values():
                if set(member)!={'communication','database'} or any(type(v) is not bool for v in member.values()):raise ValueError('Invalid toggle')
            if value['database']:raise ValueError('Historical database tools are disabled for this live runtime')
            r['controls']=copy.deepcopy(value)
            for m in self.messages[rid]:
                if not m['delivered_at'] and (not permitted(value,m['recipient'],'communication') or (m['sender'] and not permitted(value,m['sender'],'communication'))):m['cancelled_at']=now()
            self.archive.submit({'row':copy.deepcopy(r)})
            self.event(rid,None,'controls.changed',{'controls':value,'actor':actor})

    def send(self,rid,sender,recipient,text):
        if not isinstance(text,str) or not 0<len(text)<=8000:raise ValueError('Message must be 1–8000 characters')
        with self.lock:
            r=self.rows[rid]
            if r['state']!='running':raise PermissionError('Run stopped')
            if is_group(r):
                data=post(r,sender,text);mid=data['id'];deliveries=data['deliveries'];kind='board.posted'
            else:
                if recipient not in r['controls']['agents']:raise ValueError('Unknown recipient')
                if not permitted(r['controls'],recipient,'communication') or (sender and not permitted(r['controls'],sender,'communication')):raise PermissionError('Communication is off')
                mid=str(uuid.uuid4());deliveries=[{'id':mid,'recipient':recipient}];data=dict(id=mid,recipient=recipient,text=text);kind='message.sent'
            self.event(rid,sender,kind,data)
            for d in deliveries:self.messages[rid].append(dict(id=d['id'],run_id=rid,sender=sender,recipient=d['recipient'],body=text,created_at=now(),delivered_at=None,cancelled_at=None))
            return mid

    def receive(self,rid,aid,limit=1):
        with self.lock:
            if not permitted(self.rows[rid]['controls'],aid,'communication'):return []
            rows=[m for m in self.messages[rid] if m['recipient']==aid and not m['delivered_at'] and not m['cancelled_at']][:max(1,min(limit,30))]
            result=[]
            for m in rows:
                d=dict(id=m['id'],sender=m['sender'] or 'operator',text=m['body'])
                self.event(rid,aid,'message.delivered',d);m['delivered_at']=now();result.append(d)
            return result

    def snapshot(self,rid):
        with self.lock:return copy.deepcopy(dict(run=self.rows[rid],events=self.records[rid],messages=self.messages[rid]))


class LiveEvents:
    def __init__(self,store):self.store=store
    @property
    def failure(self):return self.store.archive.failure
    def submit_many(self,events):self.store.append(events)
    def close(self):pass
