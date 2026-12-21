"""In-memory adapter for the conditional manifest publication contract."""

from concurrent.futures import Future
from copy import deepcopy
from threading import RLock


class Cache:
    def __init__(self, *, max_builds=4):
        if type(max_builds) is not int or max_builds < 1:
            raise ValueError("positive build bound required")
        self._lock = RLock()
        self._pending = {}
        self._limit = max_builds
        self._epochs = {}
        self._items = {}

    def reserve(self, key):
        with self._lock:
            self._epochs[key] = self._epochs.get(key, 0) + 1
            return self._epochs[key]

    def publish(self, key, epoch, body, deadline):
        with self._lock:
            if self._epochs.get(key) != epoch or body is None:
                return False
            self._items[key] = (deadline, deepcopy(body))
            return True

    def read(self, key, now):
        with self._lock:
            if key not in self._items:
                return None
            deadline, body = self._items[key]
            if now >= deadline:
                self._items.pop(key)
                return None
            return deepcopy(body)

    def shared(self, key, now, build):
        """One fallback per authorized key, bounded across scopes on this worker."""
        with self._lock:
            ready = self.read(key, now)
            if ready is not None:
                return ready
            future = self._pending.get(key)
            owner = future is None
            if owner:
                if len(self._pending) >= self._limit:
                    raise ConnectionError("rebuild capacity reached")
                future = self._pending[key] = Future()
                epoch = self.reserve(key)
        if not owner:
            try:
                return deepcopy(future.result(timeout=5))
            except TimeoutError as exc:
                raise ConnectionError("shared result delayed") from exc
        try:
            body = build()
            if not self.publish(key, epoch, body, body["next_change"]):
                raise ConnectionError("superseded build")
            future.set_result(deepcopy(body))
            return body
        except Exception as exc:
            future.set_exception(exc)
            raise
        finally:
            with self._lock:
                del self._pending[key]
