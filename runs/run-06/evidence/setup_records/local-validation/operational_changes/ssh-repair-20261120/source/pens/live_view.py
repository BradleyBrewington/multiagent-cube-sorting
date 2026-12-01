"""Dashboard projections from the worker's live snapshot, without SQL."""
from datetime import datetime
from pens.diagnostics import aggregate
from pens.experiments import outcomes
from pens.usage import normalized_records
from pens.timeline import preview


def decode(snapshot):
    snapshot=dict(snapshot,run=dict(snapshot['run']),
        events=[dict(e) for e in snapshot['events']],
        messages=[dict(m) for m in snapshot['messages']])
    for k in ('started_at','finished_at','deadline','created_at'):
        if isinstance(snapshot['run'].get(k),str):snapshot['run'][k]=datetime.fromisoformat(snapshot['run'][k])
    for e in snapshot['events']:
        if isinstance(e['occurred_at'],str):e['occurred_at']=datetime.fromisoformat(e['occurred_at'])
    for m in snapshot['messages']:
        for k in ('created_at','delivered_at','cancelled_at'):
            if isinstance(m.get(k),str):m[k]=datetime.fromisoformat(m[k])
    return snapshot


def summary(s):
    run=s['run'];records=normalized_records(s['events'],run['id']);diagnostics=aggregate(run,records,s['messages'])
    agents=[]
    for member in run['manifest']['config']['agents']:
        aid=member['id'];a=dict(id=aid,name=member['name'],state='queued',input_tokens=0,output_tokens=0,cached_tokens=0,cache_write_tokens=0,cost_usd=0,priced_records=0,usage_records=0,turns=0,finished_turns=0,errors=0,arm_wait_seconds=0,diagnostics=diagnostics[aid]);turns=set()
        for e in records:
            if str(e['agent_id'])!=aid:continue
            d=e['data'];kind=e['type']
            if kind=='agent.state':a.update(d,state_since=e['occurred_at'])
            elif kind=='turn.started':a['turns']+=1
            elif kind=='turn.finished':a['finished_turns']+=1
            elif kind=='tool.failed':a['errors']+=1
            elif kind=='arm.acquired':a['arm_wait_seconds']+=d.get('wait_seconds',0)
            elif kind=='agent.usage':
                a['usage_records']+=1
                if d.get('source_record_id'):turns.add(d['source_record_id'].split(':')[0])
                for k in ('input_tokens','output_tokens','cached_tokens','cache_write_tokens'):a[k]+=int(d['usage'].get(k,0))
                if d.get('reported_cost_usd') is not None:a['cost_usd']+=float(d['reported_cost_usd']);a['priced_records']+=1
        a['receipt_turns']=len(turns);agents.append(a)
    episodes={}
    for e in records:
        if e['type'].startswith('episode.'):
            r=e['data'];key=(r.get('designation'),r.get('id'))
            episodes[key]=dict(arm=key[0],episode_id=key[1],pen_agent_id=r.get('pen_agent_id'),metadata=r,receipt=r,artifact_id=None,indexed=False)
    counts=dict(recorded=len(episodes),finalized=sum(x['metadata'].get('finished') is not None for x in episodes.values()),uploaded=0,indexed=0,success=0,failure=0,unknown=len(episodes),reviewed=0)
    return dict(agents=agents,ownership=next((e['data'] for e in reversed(records) if e['type']=='arm.ownership'),{}),
        recordings=dict(episodes=list(episodes.values()),counts=counts),messages=[],message_total=len(s['messages']),
        worker_host=run['manifest'].get('worker_host','protopi4'),sync_error=s['archive']['upload_error'],archive=s['archive'],
        latest_host_sample=next((e['data'] for e in reversed(records) if e['type']=='host.sample'),None),
        system_issues=[dict(type=e['type'],at=e['occurred_at'],data=e['data']) for e in records if e['type'] in ('telemetry.gap','arm.cancel_error','run.failed')],
        cost_basis='Provider usage receipts; archival upload is asynchronous',**outcomes(run,records))


def response(s,action,query):
    s=decode(s);rows=s['events'];agent=query.get('agent');before=query.get('before')
    if action=='events':
        rows=[e for e in rows if not agent or str(e['agent_id'])==agent];total=len(rows)
        if query.get('event'):return next(e for e in rows if e['id']==int(query['event']))
        if query.get('view')=='timeline':
            rows=[e for e in rows if not before or e['id']<int(before)];more=len(rows)>50;rows=rows[-50:]
            return dict(events=[dict(e,data=preview(e['data'])) for e in rows],total=total,next_before=rows[0]['id'] if more else None,preview=True)
        return dict(events=[e for e in rows if e['id']>int(query.get('after',0))][:300])
    if query.get('view')=='messages':
        rows=[e for e in rows if e['type']=='board.posted' and (not agent or str(e['agent_id'])==agent)];total=len(rows)
        if before:
            cutoff=next(e['id'] for e in rows if e['event_id']==before);rows=[e for e in rows if e['id']<cutoff]
        more=len(rows)>20;rows=rows[-20:];receipts={m['id']:m for m in s['messages']}
        messages=[dict(id=e['event_id'],sender=e['agent_id'],recipient='everyone',body=e['data']['text'],created_at=e['occurred_at'],deliveries=[receipts[d['id']] for d in e['data']['deliveries'] if d['id'] in receipts]) for e in rows]
        return dict(messages=messages,total=total,next_before=messages[0]['id'] if more else None,mode='group')
    return dict(run=s['run'],summary=summary(s))
