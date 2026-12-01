"""Pen records use the existing operational PostgreSQL connection."""
import json
import uuid
from pathlib import Path
from psycopg.types.json import Jsonb
from server.store import Conflict
from pens.model import validate, controls, identifier, permitted


class Pens:
    def __init__(self, store): self.store = store
    def initialize(self):
        from storage.viewer import initialize as initialize_storage
        initialize_storage(self.store)
        with self.store.connect() as db: db.execute(Path(__file__).with_name('schema.sql').read_text())
    def list(self):
        with self.store.connect() as db:
            return db.execute('SELECT * FROM pens ORDER BY updated_at DESC LIMIT 100').fetchall()
    def get(self, pid):
        with self.store.connect() as db:
            pen = db.execute('SELECT * FROM pens WHERE id=%s', (identifier(pid),)).fetchone()
            if not pen: raise ValueError('Unknown pen')
            return pen
    def save(self, body):
        config = validate(body['config']); pid = identifier(body.get('id') or uuid.uuid4())
        with self.store.connect() as db:
            old = db.execute('SELECT revision FROM pens WHERE id=%s FOR UPDATE', (pid,)).fetchone()
            if old:
                if body.get('revision') != old['revision']: raise Conflict('Pen changed; reload before saving')
                db.execute('UPDATE pens SET config=%s,revision=revision+1,updated_at=now() WHERE id=%s', (Jsonb(config),pid))
            else: db.execute('INSERT INTO pens(id,config) VALUES(%s,%s)', (pid,Jsonb(config)))
            return db.execute('SELECT * FROM pens WHERE id=%s', (pid,)).fetchone()
    def runs(self):
        with self.store.connect() as db:
            return db.execute('SELECT * FROM pen_runs WHERE history_deleted_at IS NULL ORDER BY created_at DESC LIMIT 100').fetchall()
    def delete_history(self, rid, actor):
        with self.store.connect() as db:
            row=db.execute('SELECT state,history_deleted_at FROM pen_runs WHERE id=%s FOR UPDATE',(identifier(rid),)).fetchone()
            if not row:raise ValueError('Unknown run')
            if row['state'] not in ('completed','stopped','failed'):
                raise Conflict('Stop the run and wait for it to finish before deleting it from history')
            if row['history_deleted_at'] is None:
                db.execute('UPDATE pen_runs SET history_deleted_at=now(),history_deleted_by=%s WHERE id=%s',(actor,rid))
            receipt=db.execute('SELECT id,history_deleted_at FROM pen_runs WHERE id=%s',(rid,)).fetchone()
        return {'ok':True,'id':str(receipt['id']),'history_deleted_at':receipt['history_deleted_at']}
    def active_runs(self):
        with self.store.connect() as db:
            return db.execute("SELECT * FROM pen_runs WHERE state IN ('queued','starting','running','stopping') ORDER BY created_at").fetchall()
    def reservations(self):
        with self.store.connect() as db:
            return db.execute("SELECT p.arm,p.run_id,r.state,r.manifest->'config'->>'name' name FROM pen_arm_reservations p JOIN pen_runs r ON r.id=p.run_id ORDER BY p.arm").fetchall()
    def run(self, rid):
        with self.store.connect() as db:
            row = db.execute('SELECT * FROM pen_runs WHERE id=%s', (identifier(rid),)).fetchone()
            if not row: raise ValueError('Unknown run')
            return row
    def start(self, pid, revision, actor):
        with self.store.connect() as db:
            db.execute("SELECT pg_advisory_xact_lock(hashtextextended('pens-start',0))")
            p = db.execute('SELECT * FROM pens WHERE id=%s FOR UPDATE', (identifier(pid),)).fetchone()
            if not p or p['revision'] != revision: raise Conflict('Reload the pen before starting')
            config = validate(p['config']); rid = str(uuid.uuid4())
            from server.ssh_access import assert_unclaimed
            for arm in config['arms']: assert_unclaimed(db,arm)
            if db.execute("SELECT 1 FROM commands c JOIN agents a ON a.agent_id=c.agent_id WHERE a.designation=ANY(%s) AND c.action IN ('return_home','reset_agent','restore_agent') AND c.status IN ('queued','delivered','applying')",(config['arms'],)).fetchone():
                raise Conflict('Wait for the return-home or reset command to finish before starting this pen')
            active=db.execute("SELECT pen_id,manifest FROM pen_runs WHERE state IN ('queued','starting','running','stopping')").fetchall()
            same=next((r for r in active if r['pen_id']==p['id'] and r['manifest'].get('pen_revision')==revision),None)
            if same:
                running=same['manifest']['config']
                raise Conflict('Revision '+str(revision)+' of '+running['name']+' already has an active run on '+(', '.join(running['arms']) or 'no arms')+'. Open it under Check in on a pen.')
            conflicts=db.execute("SELECT p.arm,r.manifest->'config'->>'name' name FROM pen_arm_reservations p JOIN pen_runs r ON r.id=p.run_id WHERE p.arm=ANY(%s) ORDER BY p.arm",(config['arms'],)).fetchall()
            if conflicts:
                raise Conflict('; '.join(r['arm']+' is reserved by '+r['name'] for r in conflicts))
            if len(active)>=4: raise Conflict('Four pens are already active; finish one before starting another')
            if config['motion'] and not config.get('task_id'): raise ValueError('Save a stable task ID before starting a physical pen run')
            from pens.distributed import assignment
            worker_host=assignment(config)
            config['execution_environment']='arm-local-v1' if worker_host!='protopi4' else 'central-v1'
            manifest = {'schema':1,'pen_revision':revision,'config':config,'actor':actor,
                        'freshness_version':2,
                        'runtime':'claude-code','worker_host':worker_host,'start_mode':'fresh_workspace',
                        'measurement':'recorder episodes and agent-reported outcomes; operator reviews recorded separately'}
            db.execute("INSERT INTO pen_runs(id,pen_id,manifest,state,controls) VALUES(%s,%s,%s,'queued',%s)",
                       (rid,pid,Jsonb(manifest),Jsonb(controls(config))))
            return rid
    def event(self, rid, aid, kind, data, eid=None, occurred_at=None):
        with self.store.connect() as db:
            row = db.execute('INSERT INTO pen_events(event_id,run_id,agent_id,type,data,occurred_at) VALUES(%s,%s,%s,%s,%s,COALESCE(%s::timestamptz,now())) ON CONFLICT(event_id) DO NOTHING RETURNING id',
                (eid or str(uuid.uuid4()),rid,aid,kind,Jsonb(data),occurred_at)).fetchone()
            return row['id'] if row else None
    def finish(self, rid, state, error=None, kind='run.finished'):
        """Publish the terminal state and its audit event in one durable commit."""
        if state not in ('completed','stopped','failed'):raise ValueError('Terminal state required')
        data={'error':error} if kind=='run.failed' else {'state':state}
        with self.store.connect() as db:
            db.execute('UPDATE pen_runs SET state=%s,error=%s,finished_at=now() WHERE id=%s',(state,error,rid))
            db.execute('INSERT INTO pen_events(event_id,run_id,type,data) VALUES(%s,%s,%s,%s)',
                       (str(uuid.uuid4()),rid,kind,Jsonb(data)))
    def events(self, rid, after=0, limit=300):
        with self.store.connect() as db:
            return db.execute('SELECT * FROM pen_events WHERE run_id=%s AND id>%s ORDER BY id LIMIT %s',
                              (identifier(rid),int(after),min(int(limit),1000))).fetchall()
    def review_pickup(self, rid, body, actor):
        from datetime import datetime, timezone
        import math
        from pens.model import bounded_text
        if type(body.get('success')) is not bool:
            raise ValueError('Choose a pickup verdict')
        notes = bounded_text(body.get('notes'), 'Review evidence')
        arm = body.get('arm'); episode = body.get('episode')
        if not isinstance(episode, str) or not episode:
            raise ValueError('Choose a recorded episode')
        seconds = body.get('pickup_seconds') if body['success'] else None
        if body['success'] and (type(seconds) not in (int, float) or not math.isfinite(seconds) or seconds < 0):
            raise ValueError('Supply a finite pickup time in seconds from run start')
        with self.store.connect() as db:
            run = db.execute('SELECT * FROM pen_runs WHERE id=%s FOR UPDATE', (identifier(rid),)).fetchone()
            if not run or not run['started_at']:
                raise ValueError('Run has not started')
            evidence = db.execute('SELECT pen_agent_id FROM pen_episode_links WHERE pen_run_id=%s AND arm=%s AND episode_id=%s LIMIT 1', (rid,arm,episode)).fetchone()
            if not evidence:
                raise ValueError('Episode must be a recording linked to this run and arm')
            end = min(run['finished_at'] or datetime.now(timezone.utc), run['deadline']) if run.get('deadline') else run['finished_at'] or datetime.now(timezone.utc)
            if seconds is not None and seconds > (end-run['started_at']).total_seconds():
                raise ValueError('Pickup time must fall within the measured run')
            data = {'arm': arm, 'episode': episode, 'success': body['success'], 'pickup_seconds': seconds,
                    'notes': notes, 'source': 'operator_review', 'actor': actor}
            db.execute('INSERT INTO pen_events(event_id,run_id,agent_id,type,data) VALUES(%s,%s,%s,%s,%s)',
                       (str(uuid.uuid4()),rid,evidence['pen_agent_id'],'attempt.reviewed',Jsonb(data)))
    def timeline(self, rid, before=None, agent=None, limit=50):
        from pens.timeline import preview
        where='run_id=%s';args=[identifier(rid)]
        if agent: where+=' AND agent_id=%s';args.append(identifier(agent))
        limit=max(1,min(int(limit),50))
        with self.store.connect() as db:
            total=db.execute('SELECT count(*) n FROM pen_events WHERE '+where,args).fetchone()['n']
            if before is not None: where+=' AND id<%s';args.append(int(before))
            rows=db.execute('SELECT * FROM pen_events WHERE '+where+' ORDER BY id DESC LIMIT %s',[*args,limit+1]).fetchall()
        more=len(rows)>limit;rows=rows[:limit];rows.reverse()
        return {'events':[{**r,'data':preview(r['data'])} for r in rows], 'total':total,
                'next_before':rows[0]['id'] if more else None, 'preview':True}

    def original_event(self, rid, event):
        with self.store.connect() as db:
            row=db.execute('SELECT * FROM pen_events WHERE run_id=%s AND id=%s',(identifier(rid),int(event))).fetchone()
            if not row: raise ValueError('Unknown event in this run')
            return row

    def message_page(self, rid, before=None, agent=None, limit=20):
        from pens.group_chat import is_group
        if is_group(self.run(rid)):
            return self.board_page(rid, before, agent, limit)
        where='run_id=%s';args=[identifier(rid)];limit=max(1,min(int(limit),20))
        if agent:where+=' AND (sender=%s OR recipient=%s)';args.extend([identifier(agent)]*2)
        with self.store.connect() as db:
            total=db.execute('SELECT count(*) n FROM pen_messages WHERE '+where,args).fetchone()['n']
            if before:
                where+=' AND (created_at,id)<(SELECT created_at,id FROM pen_messages WHERE run_id=%s AND id=%s)'
                args.extend([identifier(rid),identifier(before)])
            rows=db.execute('SELECT * FROM pen_messages WHERE '+where+' ORDER BY created_at DESC,id DESC LIMIT %s',[*args,limit+1]).fetchall()
        more=len(rows)>limit;rows=rows[:limit];rows.reverse()
        return {'messages':rows,'total':total,'next_before':str(rows[0]['id']) if more else None}
    def board_page(self, rid, before=None, agent=None, limit=20):
        limit=max(1,min(int(limit),20));where="run_id=%s AND type='board.posted'";args=[identifier(rid)]
        if agent:where+=' AND agent_id=%s';args.append(identifier(agent))
        with self.store.connect() as db:
            total=db.execute('SELECT count(*) n FROM pen_events WHERE '+where,args).fetchone()['n']
            if before:
                where+=' AND id<(SELECT id FROM pen_events WHERE run_id=%s AND event_id=%s)'
                args.extend([identifier(rid),identifier(before)])
            rows=db.execute('SELECT * FROM pen_events WHERE '+where+' ORDER BY id DESC LIMIT %s',[*args,limit+1]).fetchall()
            more=len(rows)>limit;rows=rows[:limit];rows.reverse()
            ids=[d['id'] for r in rows for d in r['data']['deliveries']]
            receipts=db.execute('SELECT id,recipient,delivered_at,cancelled_at FROM pen_messages WHERE run_id=%s AND id=ANY(%s::uuid[])',(rid,ids)).fetchall() if ids else []
        receipts={str(r['id']):r for r in receipts}
        messages=[{'id':str(r['event_id']),'sender':str(r['agent_id']) if r['agent_id'] else None,
                   'recipient':'everyone','body':r['data']['text'],'created_at':r['occurred_at'],
                   'deliveries':[receipts[d['id']] for d in r['data']['deliveries'] if d['id'] in receipts]} for r in rows]
        return {'messages':messages,'total':total,'next_before':messages[0]['id'] if more else None,'mode':'group'}
    @staticmethod
    def live_control(rid,action,actor,body=None):
        from pens.live_bridge import KEY,request
        if not KEY.exists():return False
        result=request(dict(rid=str(rid),action=action,actor=actor,body=body or {},trusted_operator=True))
        return result if result.get('available') else False

    def change_controls(self, rid, value, actor):
        if self.live_control(rid,'controls',actor,value):return
        with self.store.connect() as db:
            r = db.execute('SELECT * FROM pen_runs WHERE id=%s FOR UPDATE', (identifier(rid),)).fetchone()
            if not r or r['state'] not in ('queued','starting','running'): raise Conflict('Run is not active')
            if r['manifest'].get('worker_host','protopi4')!='protopi4' and value.get('database'):
                raise ValueError('Shared database access is not available on arm-local workers')
            if set(value) != {'communication','database','agents'}: raise ValueError('Invalid controls')
            if set(value['agents']) != {a['id'] for a in r['manifest']['config']['agents']}: raise ValueError('Unknown agent controls')
            if any(type(value[k]) is not bool for k in ('communication','database')): raise ValueError('Invalid toggle')
            for member in value['agents'].values():
                if set(member) != {'communication','database'} or any(type(v) is not bool for v in member.values()): raise ValueError('Invalid agent toggle')
            db.execute('UPDATE pen_runs SET controls=%s WHERE id=%s', (Jsonb(value),rid))
            # Disabled deliveries are cancelled, never silently replayed after re-enabling.
            for aid in value['agents']:
                if not permitted(value,aid,'communication'):
                    db.execute('UPDATE pen_messages SET cancelled_at=now() WHERE run_id=%s AND (recipient=%s OR sender=%s) AND delivered_at IS NULL AND cancelled_at IS NULL',(rid,aid,aid))
            db.execute('INSERT INTO pen_events(event_id,run_id,type,data) VALUES(%s,%s,%s,%s)',
                       (str(uuid.uuid4()),rid,'controls.changed',Jsonb({'controls':value,'actor':actor})))
    def stop(self, rid, actor):
        if self.live_control(rid,'stop',actor):return
        with self.store.connect() as db:
            db.execute("UPDATE pen_runs SET state='stopping' WHERE id=%s AND state IN ('queued','starting','running')", (identifier(rid),))
        self.event(rid,None,'run.stop_requested',{'actor':actor})
    def send(self, rid, sender, recipient, text):
        if sender is None:
            live=self.live_control(rid,'message','operator',{'recipient':recipient,'text':text})
            if live:return live
        if not isinstance(text,str) or not 0 < len(text) <= 8000: raise ValueError('Message must be 1–8000 characters')
        with self.store.connect() as db:
            r = db.execute('SELECT * FROM pen_runs WHERE id=%s FOR UPDATE', (rid,)).fetchone()
            from pens.group_chat import is_group, post
            if is_group(r):
                data=post(r,sender,text)
                for delivery in data['deliveries']:
                    db.execute('INSERT INTO pen_messages(id,run_id,sender,recipient,body) VALUES(%s,%s,%s,%s,%s)',
                               (delivery['id'],rid,sender,delivery['recipient'],text))
                db.execute('INSERT INTO pen_events(event_id,run_id,agent_id,type,data) VALUES(%s,%s,%s,%s,%s)',
                           (data['id'],rid,sender,'board.posted',Jsonb(data)))
                return data['id']
            if r['state'] != 'running': raise Conflict('Run is not running')
            if recipient not in {a['id'] for a in r['manifest']['config']['agents']}: raise ValueError('Unknown recipient')
            if not permitted(r['controls'],recipient,'communication') or (sender and not permitted(r['controls'],sender,'communication')):
                raise PermissionError('Communication is off')
            mid = str(uuid.uuid4())
            db.execute('INSERT INTO pen_messages(id,run_id,sender,recipient,body) VALUES(%s,%s,%s,%s,%s)', (mid,rid,sender,recipient,text))
            db.execute('INSERT INTO pen_events(event_id,run_id,agent_id,type,data) VALUES(%s,%s,%s,%s,%s)',
                       (str(uuid.uuid4()),rid,sender,'message.sent',Jsonb({'id':mid,'recipient':recipient,'text':text})))
            return mid
    def receive(self, rid, aid, limit=1):
        with self.store.connect() as db:
            # Empty inbox checks are read-only. FOR UPDATE dirties the run row
            # and emits WAL even when there is nothing to deliver.
            r = db.execute('SELECT controls FROM pen_runs WHERE id=%s', (rid,)).fetchone()
            if not permitted(r['controls'],aid,'communication'): return []
            if not db.execute('SELECT 1 FROM pen_messages WHERE run_id=%s AND recipient=%s AND delivered_at IS NULL AND cancelled_at IS NULL LIMIT 1',(rid,aid)).fetchone(): return []
            # Recheck under the existing lock before consuming actual messages,
            # preserving atomic permission changes and exactly-once delivery.
            r = db.execute('SELECT controls FROM pen_runs WHERE id=%s FOR UPDATE', (rid,)).fetchone()
            if not permitted(r['controls'],aid,'communication'): return []
            rows = db.execute('SELECT * FROM pen_messages WHERE run_id=%s AND recipient=%s AND delivered_at IS NULL AND cancelled_at IS NULL ORDER BY created_at LIMIT %s FOR UPDATE', (rid,aid,max(1,min(int(limit),30)))).fetchall()
            for m in rows:
                db.execute('UPDATE pen_messages SET delivered_at=now() WHERE id=%s',(m['id'],))
                db.execute('INSERT INTO pen_events(event_id,run_id,agent_id,type,data) VALUES(%s,%s,%s,%s,%s)',
                    (str(uuid.uuid4()),rid,aid,'message.delivered',Jsonb({'id':str(m['id']),'sender':str(m['sender']) if m['sender'] else 'operator','text':m['body']})))
            return [{'id':str(m['id']),'sender':str(m['sender']) if m['sender'] else 'operator','text':m['body']} for m in rows]
    def export(self, rid):
        r = self.run(rid)
        with self.store.connect() as db:
            events = db.execute('SELECT * FROM pen_events WHERE run_id=%s ORDER BY id', (rid,)).fetchall()
            messages = db.execute('SELECT * FROM pen_messages WHERE run_id=%s ORDER BY created_at', (rid,)).fetchall()
        return {'schema':1,'run':r,'events':events,'messages':messages}
