import concurrent.futures
import copy
import threading
import unittest
from unittest.mock import patch
from pens.live_read_cache import SnapshotCache


class SnapshotCacheTests(unittest.TestCase):
    def test_concurrent_panels_share_one_read(self):
        cache=SnapshotCache();started=threading.Event();release=threading.Event();calls=[]
        body=dict(action='snapshot',rid='r',token='viewer')
        def fetch(body):
            calls.append(body);started.set();release.wait(3);return dict(available=True,events=[])
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            jobs=[pool.submit(cache.get,body,fetch) for _ in range(3)]
            self.assertTrue(started.wait(1));release.set()
            values=[j.result(3) for j in jobs]
        self.assertEqual(len(calls),1);self.assertTrue(all(v is values[0] for v in values))

    def test_expiry_and_authorization_are_separate(self):
        cache=SnapshotCache(ttl=2);calls=[]
        def fetch(body):calls.append(body);return dict(available=True)
        body=dict(action='snapshot',rid='r',token='one')
        with patch('pens.live_read_cache.time.monotonic',return_value=10):
            cache.get(body,fetch);cache.get(body,fetch)
            cache.get(dict(body,token='two'),fetch)
        with patch('pens.live_read_cache.time.monotonic',return_value=13):cache.get(body,fetch)
        self.assertEqual(len(calls),3)

    def test_failed_reads_are_not_cached(self):
        cache=SnapshotCache();body=dict(action='snapshot',rid='r');calls=[]
        def fetch(body):calls.append(body);raise PermissionError('expired')
        for _ in range(2):
            with self.assertRaises(PermissionError):cache.get(body,fetch)
        self.assertEqual(len(calls),2)

    def test_stop_bypasses_pending_read_and_invalidates_it(self):
        from pens import live_bridge
        cache=SnapshotCache();started=threading.Event();release=threading.Event();calls=[]
        def request(body,timeout):
            calls.append(body['action'])
            if body['action']=='snapshot':started.set();release.wait(3)
            return dict(available=True)
        with patch.object(live_bridge,'_snapshots',cache),patch.object(live_bridge,'request',side_effect=request):
            with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
                pending=pool.submit(live_bridge.dashboard_request,dict(action='snapshot',rid='r'))
                self.assertTrue(started.wait(1))
                stopped=pool.submit(live_bridge.dashboard_request,dict(action='stop',rid='r'))
                self.assertTrue(stopped.result(1)['available']);release.set();pending.result(2)
            self.assertFalse(cache.values)
            live_bridge.dashboard_request(dict(action='snapshot',rid='r'))
        self.assertEqual(calls,['snapshot','stop','snapshot'])

    def test_projection_does_not_mutate_cached_snapshot(self):
        from pens.live_view import decode
        source=dict(run=dict(started_at='2026-11-20T17:38:11+00:00'),
            events=[dict(occurred_at='2026-11-20T17:38:12+00:00',data={'value':1})],
            messages=[dict(created_at='2026-11-20T17:38:13+00:00',delivered_at=None)])
        before=copy.deepcopy(source);result=decode(source)
        self.assertEqual(source,before);self.assertNotEqual(result['run']['started_at'],source['run']['started_at'])


if __name__=='__main__':unittest.main()
