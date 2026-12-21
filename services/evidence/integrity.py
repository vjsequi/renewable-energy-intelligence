from threading import RLock
from uuid import uuid4


class Notices:
    def __init__(self, audit):
        self.audit = audit
        self.lock = RLock()
        self._current = {}
        self._history = []
        self._state = {}

    def set(self, source, state, reference, previous=None):
        with self.lock:
            if (
                not reference
                or not source
                or state not in {"disputed", "confirmed", "cleared"}
                or (not previous and state != "disputed")
                or self._current.get(source) != previous
            ):
                raise PermissionError
            revision = uuid4().hex
            event = {
                "action": "integrity",
                "scope": source,
                "decision": state,
                "reference": reference,
                "revision": revision,
                "previous": previous,
            }
            self.audit(event.copy())
            self._history.append(event)
            self._current[source] = revision
            self._state[source] = state
            return revision

    def version(self, sources):
        with self.lock:
            return tuple(sorted(self._current[s] for s in sources if s in self._current))

    def blocked(self, sources):
        with self.lock:
            return any(self._state.get(s) in {"disputed", "confirmed"} for s in sources)
