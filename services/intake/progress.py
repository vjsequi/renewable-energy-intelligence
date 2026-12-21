"""Trusted epoch closures. A missing or discontinuous epoch cannot prove absence."""

from services.calendar import GRACE


class Progress:
    def __init__(self, epochs):
        self.epochs = frozenset(epochs)
        self.closed = {}
        self.accepted = set()

    def close(self, epoch, through, attempts, last_sequence):
        if epoch not in self.epochs:
            raise PermissionError
        if epoch in self.closed and self.closed[epoch][0] > through:
            return
        contiguous = len(attempts) == last_sequence and all(
            item[0] == n for n, item in enumerate(attempts, 1)
        )
        self.closed[epoch] = (through, contiguous)
        for _, site, end, received in attempts:
            if site and received <= through:
                self.accepted.add((site, end))

    def status(self, site, end, now):
        if (site, end) in self.accepted:
            return "Processing"
        if now < end + GRACE:
            return "Awaiting report"
        if (
            not self.epochs
            or self.epochs != self.closed.keys()
            or not all(valid and through >= end + GRACE for through, valid in self.closed.values())
        ):
            return "Delayed"
        return "Unavailable"
