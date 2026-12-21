"""In-memory adapter for the conditional manifest publication contract."""

from copy import deepcopy
from threading import Lock


class Cache:
    def __init__(self):
        self._lock = Lock()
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
