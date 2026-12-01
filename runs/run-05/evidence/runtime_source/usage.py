"""Claude result modelUsage/cost are session totals; emit per-turn deltas once."""
from monitor.usage import usage_events


class UsageLedger:
    def __init__(self): self.previous={}; self.seen=set()

    def receipts(self, record, model, run, turn):
        session=record.get('session_id') or 'unknown-session'
        key=(session,turn)
        if key in self.seen: return []
        self.seen.add(key)
        if record.get('provider')=='codex':
            events=usage_events({'type':'turn.completed','usage':record.get('usage')},
                {'provider':'codex','model':record.get('model',model),'run_id':run},turn)
            return [dict(item,session_id=session,usage_basis='per_turn_usage',cost_basis='not_reported') for item in events]
        output=[]
        for item in usage_events(record,{'provider':'claude','model':model,'run_id':run},turn):
            slot=(session,item['model']);old=self.previous.get(slot)
            cumulative=bool(record.get('modelUsage'))
            cost=item.get('reported_cost_usd')
            snapshot={'usage':dict(item['usage']),'cost':cost}
            if old:
                if cumulative:
                    if any(v<old['usage'].get(k,0) for k,v in item['usage'].items()):
                        item['usage']={};item['usage_gap']='Provider session counters decreased'
                    else:item['usage']={k:v-old['usage'].get(k,0) for k,v in item['usage'].items()}
                if cost is not None:
                    item['reported_cost_usd']=cost-old['cost'] if old['cost'] is not None and cost>=old['cost'] else None
            self.previous[slot]=snapshot
            item.update(session_id=session,usage_basis='per_turn_delta' if cumulative else 'per_turn_usage',cost_basis='session_cost_delta')
            output.append(item)
        return output


def normalized_records(records, run):
    """Rebuild historical totals from preserved provider receipts, without rewriting logs."""
    from collections import defaultdict
    ledgers=defaultdict(UsageLedger);covered=set();canonical=[]
    for event in records:
        if event['type']!='provider.event':continue
        data=event['data'];record=data.get('record',{})
        if record.get('type')!='result':continue
        aid=str(event['agent_id']);covered.add(aid)
        for receipt in ledgers[aid].receipts(record,'unknown',run,data['turn_id']):
            canonical.append({**event,'type':'agent.usage','data':receipt})
    return sorted([e for e in records if e['type']!='provider.event' and not(e['type']=='agent.usage' and str(e['agent_id']) in covered)]+canonical,
                  key=lambda e:e['occurred_at'])
