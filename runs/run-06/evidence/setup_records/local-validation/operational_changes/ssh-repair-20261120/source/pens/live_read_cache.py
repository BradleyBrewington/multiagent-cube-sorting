"""Coalesce dashboard snapshot reads without caching commands."""
import threading
import time


class SnapshotCache:
    def __init__(self, ttl=2, limit=4):
        self.ttl=ttl;self.limit=limit;self.condition=threading.Condition()
        self.values={};self.pending=set();self.generation={}

    def invalidate(self, rid):
        with self.condition:
            self.generation[rid]=self.generation.get(rid,0)+1
            self.values={k:v for k,v in self.values.items() if k[0]!=rid}
            self.condition.notify_all()

    def get(self, body, fetch):
        if body.get('action')!='snapshot':raise ValueError('Snapshots only')
        key=(body['rid'],body.get('token',''),bool(body.get('trusted_operator')))
        with self.condition:
            while True:
                now=time.monotonic()
                self.values={k:v for k,v in self.values.items() if v[0]>now}
                if key in self.values:return self.values[key][1]
                if key not in self.pending:break
                self.condition.wait()
            self.pending.add(key);generation=self.generation.get(key[0],0)
        try:
            value=fetch(body)
            with self.condition:
                if value.get('available') and self.generation.get(key[0],0)==generation:
                    while len(self.values)>=self.limit:self.values.pop(next(iter(self.values)))
                    self.values[key]=(time.monotonic()+self.ttl,value)
            return value
        finally:
            with self.condition:
                self.pending.discard(key);self.condition.notify_all()
