"""Dashboard sidecar: existing login, PostgreSQL and nginx origin."""
import csv
from io import StringIO
import json
import re
from pathlib import Path
from urllib.parse import urlsplit,parse_qs
import urllib.request
from server.app import App,FleetHTTPServer,handler,encode
from pens.store import Pens
from pens.runtime import remote
from pens.model import ARMS, UNAVAILABLE_ARMS, readiness_error
from pens.diagnostics import aggregate
from concurrent.futures import ThreadPoolExecutor
from pens.experiments import outcomes, experiments


def inspect_arm(arm,motion=True):
    if arm in UNAVAILABLE_ARMS:
        return {'arm': arm, 'unavailable': True, 'error': UNAVAILABLE_ARMS[arm]}
    try:
        result = remote(arm, {'action': 'preflight'}, timeout=12)
        error = readiness_error(result,motion=motion)
        return {**result, 'ready': error is None, **({'error': error} if error else {})}
    except Exception as error:
        return {'arm': arm, 'ready': False, 'error': str(error)}


def summary(pens,rid):
    run=pens.run(rid)
    with pens.store.connect() as db:
        ownership=db.execute("SELECT data FROM pen_events WHERE run_id=%s AND type='arm.ownership' ORDER BY id DESC LIMIT 1",(rid,)).fetchone()
        states=db.execute("SELECT DISTINCT ON(agent_id) agent_id,data,occurred_at FROM pen_events WHERE run_id=%s AND type='agent.state' ORDER BY agent_id,id DESC",(rid,)).fetchall()
        records=db.execute("SELECT agent_id,type,data,occurred_at FROM pen_events WHERE run_id=%s AND (type IN ('agent.usage','turn.started','turn.finished','attempt.reported','attempt.reviewed','tool.started','tool.finished','tool.failed','arm.acquired','agent.state','host.sample','telemetry.gap','arm.cancel_error','run.failed') OR (type='provider.event' AND data->'record'->>'type'='result')) ORDER BY id",(rid,)).fetchall()
        messages=db.execute('SELECT * FROM pen_messages WHERE run_id=%s ORDER BY created_at,id',(rid,)).fetchall()
    from pens.usage import normalized_records
    records=normalized_records(records,rid)
    diagnostics=aggregate(run,records,messages)
    agents={a['id']:{'id':a['id'],'name':a['name'],'state':'queued','input_tokens':0,'output_tokens':0,
          'cached_tokens':0,'cache_write_tokens':0,'cost_usd':0,'priced_records':0,'usage_records':0,
          'turns':0,'finished_turns':0,'errors':0,'arm_wait_seconds':0} for a in run['manifest']['config']['agents']}
    usage_turns={aid:set() for aid in agents}
    for s in states:
        aid=str(s['agent_id'])
        if aid in agents:agents[aid].update(s['data'],state_since=s['occurred_at'])
    for r in records:
        aid=str(r['agent_id']);d=r['data'];a=agents.get(aid)
        if not a:continue
        if r['type']=='agent.usage':
            a['usage_records']+=1
            if d.get('source_record_id'):usage_turns[aid].add(d['source_record_id'].split(':')[0])
            for k in ('input_tokens','output_tokens','cached_tokens','cache_write_tokens'):a[k]+=int(d['usage'].get(k,0))
            if d.get('reported_cost_usd') is not None:a['cost_usd']+=float(d['reported_cost_usd']);a['priced_records']+=1
        elif r['type']=='turn.started':a['turns']+=1
        elif r['type']=='turn.finished':a['finished_turns']+=1
        elif r['type']=='tool.failed':a['errors']+=1
        elif r['type']=='arm.acquired':a['arm_wait_seconds']+=d.get('wait_seconds',0)
    for aid,a in agents.items():
        a['diagnostics']=diagnostics[aid];a['receipt_turns']=len(usage_turns[aid])
    from storage.provenance import run_episodes
    sync_path=Path('/var/lib/armfarm-server/pens')/str(run['id'])/'sync-error.json'
    try:sync_error=json.loads(sync_path.read_text())
    except (FileNotFoundError,ValueError):sync_error=None
    return {'ownership':ownership['data'] if ownership else {},'recordings':run_episodes(pens.store,rid),'agents':list(agents.values()),'messages':messages,
            'worker_host':run['manifest'].get('worker_host','protopi4'),'sync_error':sync_error,
            'latest_host_sample':next((r['data'] for r in reversed(records) if r['type']=='host.sample'),None),
            'system_issues':[dict(type=r['type'],at=r['occurred_at'],data=r['data']) for r in records if r['type'] in ('telemetry.gap','arm.cancel_error','run.failed')],**outcomes(run,records),
            'cost_basis':'Provider session totals differenced per turn; API equivalent, not subscription invoice spend'}


def overview(value):
    """Keep run cards small; full metadata and messages have their own views."""
    from copy import deepcopy
    result=deepcopy(value)
    result['message_total']=len(result.pop('messages'))
    result['messages']=[]
    for row in result['recordings']['episodes']:
        row.pop('receipt',None)
        row['metadata']={k:v for k,v in row['metadata'].items() if k in
            ('success','frames','episode_purpose','provenance_status','collector_name','training_ready','quality_flags')}
    return result


def routes(app,pens):
    class Handler(handler(app)):
        def route(self,method):
            path=urlsplit(self.path).path
            if method=='GET' and path in ('/pens','/pens.js','/pens.css','/pens-api/results.js'):
                name={'/pens':'index.html','/pens.js':'app.js','/pens.css':'app.css','/pens-api/results.js':'results.js'}[path]
                return self.reply(200,(Path(__file__).parent/'static'/name).read_bytes(),
                    'text/javascript' if name.endswith('.js') else 'text/css' if name.endswith('.css') else 'text/html; charset=utf-8')
            # A run-scoped capability is issued only after the existing account
            # check. Live reads, Stop, toggles and chat then bypass SQL entirely.
            parts=path.strip('/').split('/')
            live_route=len(parts) in (3,4) and parts[:2]==['pens-api','runs']
            live_action=parts[3] if len(parts)==4 else ''
            live_route=live_route and ((method=='GET' and live_action in ('','events')) or (method=='POST' and live_action in ('stop','controls','message')))
            live_token=self.headers.get('X-ArmFarm-Live','') if live_route else ''
            if live_token:
                if method=='POST' and self.headers.get('X-ArmFarm-Request')!='1':raise PermissionError('Request header required')
                origin=self.headers.get('Origin')
                if origin and urlsplit(origin).netloc!=self.headers.get('Host'):raise PermissionError('Cross-origin request rejected')
                from pens.live_bridge import dashboard_request as live_request
                from pens.live_view import response as live_response
                value=live_request(dict(rid=parts[2],action='snapshot' if method=='GET' else live_action,token=live_token,body=self.body() if method=='POST' else {}))
                if not value.get('available'):raise ValueError('Live worker restarted; reload and authenticate again')
                query={k:v[0] for k,v in parse_qs(urlsplit(self.path).query).items()}
                return self.reply(200,live_response(value,live_action,query) if method=='GET' else value)
            principal=app.accounts.principal(self.headers);app.accounts.require(principal)
            if method=='POST':
                app.accounts.require(principal,('admin','editor','operator'))
                if self.headers.get('X-ArmFarm-Request')!='1':raise PermissionError('Request header required')
                origin=self.headers.get('Origin')
                if origin and urlsplit(origin).netloc!=self.headers.get('Host'):raise PermissionError('Cross-origin request rejected')
            actor=app.accounts.actor(principal)
            if live_route and Path('/var/lib/armfarm-server/pens/live-control.key').exists():
                from pens.live_bridge import dashboard_request as live_request
                from pens.live_view import response as live_response
                issued=live_request(dict(rid=parts[2],action='issue',role=principal['role'],actor=actor))
                if issued.get('available'):
                    value=live_request(dict(rid=parts[2],action='snapshot' if method=='GET' else live_action,token=issued['token'],body=self.body() if method=='POST' else {}))
                    query={k:v[0] for k,v in parse_qs(urlsplit(self.path).query).items()}
                    result=live_response(value,live_action,query) if method=='GET' else value
                    return self.reply(200,dict(result,_live_token=issued['token']))
            if path.startswith('/pens-api/campaigns/'):
                from pens.campaign import status,start_next
                cid=path.removeprefix('/pens-api/campaigns/')
                if method=='GET':
                    query=parse_qs(urlsplit(self.path).query)
                    if query.get('image'):
                        from pens.campaign import path as campaign_path
                        name=query['image'][0]
                        if name not in ('arm-001-top','arm-002-top'):raise ValueError('Unknown reference image')
                        return self.reply(200,campaign_path(cid).with_name(cid+'-'+name+'.jpg').read_bytes(),'image/jpeg')
                    return self.reply(200,status(pens,cid))
                if method=='POST':
                    with urllib.request.urlopen('http://127.0.0.1:8097',timeout=2) as res:ready=json.load(res)
                    if not ready['ready']:raise ValueError('Agent worker is not ready')
                    return self.reply(201,start_next(pens,cid,self.body(),actor,inspect_arm))
            if path=='/pens-api/pens':
                return self.reply(200,{'pens':pens.list()} if method=='GET' else pens.save(self.body()))
            if path=='/pens-api/experiments' and method=='GET':
                query={k:v[0] for k,v in parse_qs(urlsplit(self.path).query).items()}
                if query.get('view')=='studies':
                    from pens.experiments import study_summaries
                    return self.reply(200,{'studies':study_summaries(pens.store)})
                if query.get('view')=='reviews':
                    from pens.experiments import pending_reviews
                    return self.reply(200,pending_reviews(pens.store))
                result=experiments(pens.store,query.get('experiment'))
                if not query.get('experiment'):
                    from pens.campaign import ROOT
                    result['campaigns']=[p.stem for p in sorted(ROOT.glob('*.json'))
                                         if re.fullmatch(r'[a-z0-9][a-z0-9-]{0,99}',p.stem)]
                if query.get('format')=='csv':
                    columns=['id','name','experiment','repetition','condition_id','arm_count','arms','agent_count','state','outcome','valid_trial','inclusion_status','review_status','pending_success_reviews','rejected_success_reviews','first_reported_success_timing_basis','started_at','limit_seconds','elapsed_seconds','first_reported_success_seconds','first_verified_pickup_seconds','arm_wait_seconds','tokens','cost_usd','turns','receipt_turns','setup','condition']
                    output=StringIO();writer=csv.writer(output);writer.writerow(columns)
                    for trial in result['trials']:
                        row=[]
                        for key in columns:
                            value=trial.get(key)
                            if isinstance(value,(dict,list)):value=json.dumps(value)
                            # Preserve labels as text when opened by spreadsheet software.
                            if isinstance(value,str) and value.startswith(('=','+','-','@','\t','\r')):value="'"+value
                            row.append(value)
                        writer.writerow(row)
                    return self.reply(200,output.getvalue().encode(),'text/csv',{'Content-Disposition':'attachment; filename="scaling-trials.csv"'})
                return self.reply(200,result)
            if path=='/pens-api/resources' and method=='GET':
                with ThreadPoolExecutor(max_workers=4) as pool:arms=list(pool.map(inspect_arm,ARMS))
                reservations={r['arm']:r for r in pens.reservations()}
                for arm in arms:
                    if arm['arm'] in reservations:
                        arm.update(ready=False,reservation=reservations[arm['arm']])
                try:
                    with urllib.request.urlopen('http://127.0.0.1:8097',timeout=2) as res:worker=json.load(res)
                except Exception:worker={'ready':False}
                return self.reply(200,{'arms':arms,'worker':worker,'max_agents':4,'max_concurrent_pens':4,'access_modes':['context_tools']})
            if path=='/pens-api/runs':
                if method=='GET':
                    query={k:v[0] for k,v in parse_qs(urlsplit(self.path).query).items()}
                    if query.get('view')=='analytics':
                        from pens.history import history
                        return self.reply(200,history(pens.store,query.get('before'),filters=query))
                    return self.reply(200,{'runs':pens.runs()})
                body=self.body()
                try:
                    with urllib.request.urlopen('http://127.0.0.1:8097',timeout=2) as res:ready=json.load(res)
                except Exception:raise ValueError('Agent worker is unavailable')
                if not ready['ready']:raise ValueError('Agent worker is not ready')
                pen=pens.get(body['pen_id'])
                if pen['revision']!=body['revision']:raise ValueError('Reload the pen before starting')
                from pens.distributed import assignment,request as worker_request
                target=assignment(pen['config'])
                if target!='protopi4':
                    local=worker_request(target,{'action':'health'})
                    if not local['ready']:raise ValueError(target+': local worker is not ready')
                    if pen['config']['motion'] and not local.get('motion_enabled'):
                        raise ValueError(target+': physical trials remain disabled during Pi 5 validation')
                expected_mode='physical' if pen['config']['motion'] else 'observe'
                if body.get('execution_mode')!=expected_mode:
                    raise ValueError('Reload the pen and choose its execution mode before starting')
                conflicts=[r for r in pens.reservations() if r['arm'] in pen['config']['arms']]
                if conflicts:raise ValueError('; '.join(r['arm']+' is reserved by '+r['name'] for r in conflicts))
                with ThreadPoolExecutor(max_workers=4) as pool:
                    checks=list(pool.map(lambda arm:inspect_arm(arm,pen['config']['motion']),pen['config']['arms']))
                errors=[check['arm']+': '+check['error'] for check in checks if check.get('error')]
                if errors:raise ValueError('; '.join(errors))
                return self.reply(201,{'id':pens.start(body['pen_id'],body['revision'],actor)})
            parts=path.strip('/').split('/')
            if len(parts)>=3 and parts[:2]==['pens-api','runs']:
                rid=parts[2];run=pens.run(rid)
                if len(parts)==3 and method=='GET':
                    query={k:v[0] for k,v in parse_qs(urlsplit(self.path).query).items()}
                    if query.get('view')=='messages':return self.reply(200,pens.message_page(rid,query.get('before'),query.get('agent')))
                    value=summary(pens,rid)
                    return self.reply(200,{'run':run,'summary':overview(value) if query.get('view')=='overview' else value})
                action=parts[3] if len(parts)==4 else ''
                if action=='evidence' and method=='GET':
                    from pens.evidence import evidence
                    return self.reply(200,{**evidence(pens,rid),'can_review':principal['role'] in ('admin','editor','operator')})
                if action=='image' and method=='GET':
                    from pens.evidence import image_bytes
                    query=parse_qs(urlsplit(self.path).query)
                    return self.reply(200,image_bytes(pens,rid,query['event'][0]),'image/jpeg',{'Cache-Control':'private, max-age=3600'})
                if action=='events' and method=='GET':
                    query={k:v[0] for k,v in parse_qs(urlsplit(self.path).query).items()}
                    if query.get('event'):
                        event=pens.original_event(rid,query['event'])
                        return self.reply(200,event,extra={'Content-Disposition':f'attachment; filename="pen-event-{event["id"]}.json"'})
                    if query.get('view')=='timeline':
                        return self.reply(200,pens.timeline(rid,query.get('before'),query.get('agent')))
                    after=query.get('after','0')
                    return self.reply(200,{'events':pens.events(rid,after)})
                if action=='export' and method=='GET':return self.reply(200,{**pens.export(rid),'summary':summary(pens,rid)},extra={'Content-Disposition':f'attachment; filename="pen-run-{rid}.json"'})
                if action=='csv' and method=='GET':
                    output=StringIO();writer=csv.writer(output);writer.writerow(['event_id','time','agent_id','type','data_json'])
                    for e in pens.export(rid)['events']:writer.writerow([e['event_id'],e['occurred_at'],e['agent_id'],e['type'],json.dumps(e['data'],default=encode)])
                    return self.reply(200,output.getvalue().encode(),'text/csv',{'Content-Disposition':f'attachment; filename="pen-events-{rid}.csv"'})
                if method=='POST':
                    body=self.body()
                    if action=='stop':pens.stop(rid,actor)
                    elif action=='delete-history':return self.reply(200,pens.delete_history(rid,actor))
                    elif action=='controls':pens.change_controls(rid,body,actor)
                    elif action=='message':pens.send(rid,None,body['recipient'],body['text'])
                    elif action=='review':
                        pens.review_pickup(rid,body,actor)
                    else:return self.reply(404,{'error':'Unknown action'})
                    return self.reply(200,{'ok':True})
            return self.reply(404,{'error':'Unknown pen endpoint'})
    return Handler


def main():
    app=App(json.loads(Path('/etc/armfarm-server/config.json').read_text()))
    pens=Pens(app.store);pens.initialize()
    FleetHTTPServer(('127.0.0.1',8096),routes(app,pens)).serve_forever()


if __name__=='__main__':main()
