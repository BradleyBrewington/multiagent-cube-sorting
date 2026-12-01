"""Run-scoped ownership spanning multiple serialized physical calls."""
import threading


class Ownership:
    def __init__(self):
        self.lock = threading.RLock()
        self.owners = {}
        self.waiters = {}

    def snapshot(self, run):
        with self.lock:
            return {arm: {'owner': self.owners.get((run, arm)),
                          'waiting': list(self.waiters.get((run, arm), []))}
                    for rid, arm in set(self.owners) | set(self.waiters) if rid == run}

    def acquire(self, run, arm, agent):
        with self.lock:
            key = (run, arm); owner = self.owners.get(key)
            queue = self.waiters.setdefault(key, [])
            if owner == agent: return True
            if owner is None and (not queue or queue[0] == agent):
                self.owners[key] = agent
                if agent in queue: queue.remove(agent)
                return True
            if agent not in queue: queue.append(agent)
            return False

    def release(self, run, arm, agent, recipient=None):
        with self.lock:
            key = (run, arm)
            if self.owners.get(key) != agent: raise PermissionError('Only the arm owner can release or hand off')
            self.owners[key] = recipient
            queue = self.waiters.setdefault(key, [])
            if recipient in queue: queue.remove(recipient)

    def remove(self, run, agent=None):
        with self.lock:
            for key in list(set(self.owners) | set(self.waiters)):
                if key[0] != run: continue
                if agent is None:
                    self.owners.pop(key, None); self.waiters.pop(key, None)
                else:
                    if self.owners.get(key) == agent: self.owners[key] = None
                    if agent in self.waiters.get(key, []): self.waiters[key].remove(agent)
