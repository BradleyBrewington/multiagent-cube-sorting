"""Bounded group commit. Acknowledgment means PostgreSQL committed durably.

The database WAL is the authoritative journal. Concurrent callers share a
transaction rather than fsyncing a second JSONL journal and then committing
one database transaction each. No event is acknowledged from a memory queue.
"""
from collections import deque
import threading
from psycopg.types.json import Jsonb


INSERT = ('INSERT INTO pen_events(event_id,run_id,agent_id,type,data,occurred_at) '
          'VALUES(%s,%s,%s,%s,%s,%s) ON CONFLICT(event_id) DO NOTHING')


class EventWriter:
    def __init__(self, store, delay=.005, batch_size=256, capacity=2048):
        self.store=store;self.delay=delay;self.batch_size=batch_size;self.capacity=capacity
        self.condition=threading.Condition();self.queue=deque();self.thread=None
        self.closed=False;self.failure=None;self.connection=None

    def submit(self, event):
        self.submit_many([event])

    def submit_many(self, events):
        if not events:return
        done=threading.Event();ticket=[events,done,None]
        with self.condition:
            while len(self.queue)>=self.capacity and not self.closed and not self.failure:
                self.condition.wait()
            if self.failure:raise RuntimeError('Event persistence failed') from self.failure
            if self.closed:raise RuntimeError('Event writer closed')
            self.queue.append(ticket)
            if self.thread is None:
                self.thread=threading.Thread(target=self._run,name='pen-event-commit',daemon=True)
                self.thread.start()
            self.condition.notify_all()
        done.wait()
        if ticket[2]:raise RuntimeError('Event was not acknowledged as durable') from ticket[2]

    def _commit(self, events):
        if self.connection is None:
            self.connection=self.store.connect()
            self.connection.autocommit=True
            self.connection.execute('SET synchronous_commit = on')
        with self.connection.transaction():
            with self.connection.cursor() as cursor:
                cursor.executemany(INSERT,[(e['eid'],e['rid'],e['aid'],e['kind'],Jsonb(e['data']),e['occurred_at']) for e in events])

    def _run(self):
        try:
            while True:
                with self.condition:
                    while not self.queue and not self.closed:self.condition.wait()
                    if not self.queue:return
                    # Keep the full collection window: waking on the second
                    # producer splits four peers into multiple disk flushes.
                    if not self.closed:self.condition.wait_for(
                        lambda:self.closed or len(self.queue)>=self.batch_size,
                        timeout=self.delay)
                    batch=[self.queue.popleft() for _ in range(min(len(self.queue),self.batch_size))]
                    self.condition.notify_all()
                try:self._commit([event for ticket in batch for event in ticket[0]])
                except Exception as error:
                    with self.condition:
                        self.failure=error
                        batch.extend(self.queue);self.queue.clear();self.condition.notify_all()
                    for ticket in batch:ticket[2]=error;ticket[1].set()
                    return
                for ticket in batch:ticket[1].set()
        finally:
            if self.connection is not None:self.connection.close()

    def close(self):
        with self.condition:
            self.closed=True;self.condition.notify_all()
        if self.thread:self.thread.join()
        if self.failure:raise RuntimeError('Event persistence failed') from self.failure
