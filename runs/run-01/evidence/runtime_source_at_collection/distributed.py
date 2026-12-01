"""Central scheduling and idempotent ingestion for arm-local workers."""
import base64
import hashlib
import json
from pathlib import Path
import subprocess
import threading
import time
from psycopg.types.json import Jsonb
from pens.model import identifier

ROOT=Path('/var/lib/armfarm-server/pens')
CONFIG=Path('/etc/armfarm-server/pen-workers.json')

class Rejected(RuntimeError):pass


def assignment(config):
    settings=json.loads(CONFIG.read_text()) if CONFIG.exists() else {}
    target=config.get('validation_worker')
    if target and (config['arms'] or config['motion'] or config.get('task_id')!='runtime-status-validation'):
        raise ValueError('Explicit validation worker is only for non-motion infrastructure tests')
    if not target and len(config['arms'])==1:target=config['arms'][0]
    if target not in settings.get('workers',{}):
        if config.get('validation_worker'):raise ValueError('Requested validation worker is unavailable')
        return 'protopi4'
    if config['database']:raise ValueError('Turn off shared database access for arm-local execution')
    return target


def request(target,body):
    settings=json.loads(CONFIG.read_text())['workers'][target]
    args=['ssh','-F','/dev/null','-o','BatchMode=yes','-o','ConnectTimeout=4',
          '-o','StrictHostKeyChecking=yes','-o','UserKnownHostsFile='+str(ROOT/'known_hosts'),
          '-o','HostKeyAlias='+target+'.local','-i',str(ROOT/'worker-key'),'armfarm@'+settings['host']]
    p=subprocess.run(args,input=json.dumps(body,default=str)+'\n',text=True,capture_output=True,timeout=20)
    if p.returncode:raise RuntimeError('Pi worker unavailable: '+p.stderr[-200:])
    response=json.loads(p.stdout)
    if not response.get('ok'):raise Rejected(response.get('error','Worker rejected request'))
    return response['result']


def ingest(worker,rid,batch):
    # Evidence is durable on the server before publishing the events that link it.
    import os
    for image in batch['images']:
        raw=base64.b64decode(image['data'],validate=True)
        if hashlib.sha256(raw).hexdigest()!=image['sha256']:raise ValueError('Evidence hash mismatch')
        path=ROOT/identifier(rid)/identifier(image['agent'])/'workspace'/(identifier(image['operation'])+'.jpg')
        path.parent.mkdir(parents=True,exist_ok=True)
        if not path.exists():
            temp=path.with_suffix('.tmp')
            with temp.open('wb') as out:out.write(raw);out.flush();os.fsync(out.fileno())
            temp.replace(path)
            fd=os.open(path.parent,os.O_RDONLY)
            try:os.fsync(fd)
            finally:os.close(fd)
    events=batch['events']
    if any(e['rid']!=rid for e in events):raise ValueError('Cross-run event rejected')
    worker.event_writer.submit_many(events)
    # Derived message/episode indexes are replayable; original events are canonical.
    with worker.pens.store.connect() as db:
        for e in events:
            d=e['data']
            if e['kind']=='board.posted':
                for delivery in d['deliveries']:
                    db.execute('INSERT INTO pen_messages(id,run_id,sender,recipient,body,created_at) VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT(id) DO NOTHING',
                        (delivery['id'],rid,e['aid'],delivery['recipient'],d['text'],e['occurred_at']))
            if e['kind']=='message.sent':
                db.execute('INSERT INTO pen_messages(id,run_id,sender,recipient,body,created_at) VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT(id) DO NOTHING',
                    (d['id'],rid,e['aid'],d['recipient'],d['text'],e['occurred_at']))
            elif e['kind']=='message.delivered':
                db.execute('UPDATE pen_messages SET delivered_at=%s WHERE id=%s AND run_id=%s',(e['occurred_at'],d['id'],rid))
        row=batch['row']
        if row.get('started_at'):
            db.execute("UPDATE pen_runs SET started_at=%s,deadline=%s,state=CASE WHEN state='starting' THEN 'running' ELSE state END WHERE id=%s AND state IN ('starting','running','stopping') AND started_at IS NULL",
                (row['started_at'],row['deadline'],rid))
    for e in events:
        if e['kind'].startswith('episode.'):
            worker.link_episode(e['data'])


def coordinate(worker,row,target):
    rid=str(row['id']);done=threading.Event();started=False;cursor=0
    # Controls and lease renewal never wait for the bulk event upload transaction.
    def controls():
        while not done.is_set():
            try:
                current=worker.pens.run(rid)
                with worker.pens.store.connect() as db:
                    messages=db.execute('SELECT id,sender,recipient,body FROM pen_messages WHERE run_id=%s AND sender IS NULL AND delivered_at IS NULL AND cancelled_at IS NULL',(rid,)).fetchall()
                request(target,dict(action='control',rid=rid,controls=current['controls'],
                    stop=worker.stop_event.is_set() or current['state']=='stopping',messages=messages))
            except Exception:pass # Local monotonic watchdog cancels on loss of contact.
            done.wait(2)
    thread=None
    try:
        while not worker.stop_event.is_set():
            try:
                if not started:
                    try:request(target,dict(action='start',rid=rid,row=row))
                    except Rejected as error:
                        worker.pens.finish(rid,'failed',str(error),'run.failed');return
                    started=True
                    thread=threading.Thread(target=controls,daemon=True);thread.start()
                batch=request(target,dict(action='poll',rid=rid,after=cursor))
                ingest(worker,rid,batch)
                error_path=ROOT/rid/'sync-error.json'
                if error_path.exists():error_path.unlink()
                if batch['events']:cursor=batch['events'][-1]['seq']
                local=batch['row']
                if local['state'] in ('completed','failed','stopped') and not batch['more']:
                    with worker.pens.store.connect() as db:
                        db.execute('UPDATE pen_runs SET state=%s,started_at=%s,deadline=%s,finished_at=%s,error=%s WHERE id=%s',
                            (local['state'],local.get('started_at'),local.get('deadline'),local['finished_at'],local.get('error'),rid))
                    return
                if not batch['more']:done.wait(1)
            except Exception as error:
                # Retain the reservation until the Pi confirms cancellation. Retrying a
                # start is idempotent and can never restart an old local run.
                path=ROOT/rid/'sync-error.json';path.parent.mkdir(parents=True,exist_ok=True)
                path.write_text(json.dumps({'error':str(error),'at':time.time()}))
                done.wait(2)
    finally:
        if started:
            try:request(target,dict(action='control',rid=rid,controls=worker.pens.run(rid)['controls'],stop=True))
            except Exception:pass
        done.set()
        if thread:thread.join(timeout=25)
