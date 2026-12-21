"""In-memory adapter for the conditional manifest publication contract."""

import json
from concurrent.futures import Future
from copy import deepcopy
from threading import RLock

from services.read.versions import version


class Cache:
    def __init__(self, *, max_builds=4):
        if type(max_builds) is not int or max_builds < 1:
            raise ValueError("positive build bound required")
        self._lock = RLock()
        self._pending = {}
        self._limit = max_builds
        self._epochs = {}
        self._items = {}
        self._parts = {}

    def reserve(self, key):
        with self._lock:
            self._epochs[key] = self._epochs.get(key, 0) + 1
            return self._epochs[key]

    def _discard(self, key):
        if key in self._items:
            for ref, _ in self._items.pop(key)[-1]:
                self._parts.pop(ref, None)

    @staticmethod
    def _pages(rows):
        page = []
        used = 2
        for row in rows:
            size = len(json.dumps(row, default=str, allow_nan=False).encode()) + 2
            if size + 2 >= 1048576:
                raise ConnectionError("detail exceeds publication limit")
            if len(page) == 25 or used + size >= 1048576:
                yield page
                used, page = 2, []
            page.append(row)
            used += size
        yield page

    def publish(self, key, epoch, body, deadline):
        with self._lock:
            if self._epochs.get(key) != epoch or body is None:
                return False
            header = deepcopy(body)
            path = ()
            if isinstance(header, dict) and isinstance(header.get("value"), list):
                path = ("value",)
                rows = header.pop("value")
            elif (
                isinstance(header, dict)
                and isinstance(header.get("value"), dict)
                and any(isinstance(header["value"].get(k), list) for k in ("sites", "windows"))
            ):
                key_name = "windows" if "windows" in header["value"] else "sites"
                path = ("value", key_name)
                rows = header["value"].pop(key_name)
            else:
                rows, header = [header], None
            parts = {(key, epoch, n): page for n, page in enumerate(self._pages(rows))}
            refs = tuple((ref, version(ref, page)) for ref, page in parts.items())
            if len(json.dumps([header, refs], default=str).encode()) >= 1048576:
                raise ConnectionError("manifest exceeds publication limit")
            self._discard(key)
            self._parts.update(parts)
            self._items[key] = (deadline, header, path, refs)
            return True

    def read(self, key, now):
        with self._lock:
            if key not in self._items:
                return None
            deadline, header, path, refs = self._items[key]
            if now >= deadline or any(
                ref not in self._parts or version(ref, self._parts[ref]) != digest
                for ref, digest in refs
            ):
                self._discard(key)
                return None
            rows = deepcopy([row for ref, _ in refs for row in self._parts[ref]])
            if not path:
                return rows[0]
            result = deepcopy(header)
            target = result if len(path) == 1 else result["value"]
            target[path[-1]] = rows
            return result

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
