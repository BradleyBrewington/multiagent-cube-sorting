"""Worker-only bounded connection reuse; other services retain their own stores."""
import threading
from psycopg.rows import dict_row
from psycopg_pool import ConnectionPool
from server.store import Store


class PooledStore(Store):
    def __init__(self, dsn):
        super().__init__(dsn)
        self.pool=ConnectionPool(dsn,min_size=4,max_size=8,open=False,timeout=10,
                                 kwargs={'row_factory':dict_row,'connect_timeout':5})
        self.lock=threading.Lock();self.opened=False

    def connect(self):
        with self.lock:
            if not self.opened:
                self.pool.open(wait=True,timeout=10);self.opened=True
        return self.pool.connection()

    def close(self):self.pool.close()
