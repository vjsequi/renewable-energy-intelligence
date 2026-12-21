"""Track proven part availability independently of issue time and retries."""

import json
from datetime import timedelta
from decimal import Decimal, InvalidOperation

from services.calendar import utc
from services.config.sites import SITES
from services.read.versions import version


class Run:
    def __init__(self, identity, first_seen, issued, parts):
        if not identity or type(parts) != int or parts < 1:
            raise ValueError("invalid run")
        self.id = identity
        self.first_seen = utc(first_seen)
        self.issue = utc(issued) if issued else None
        self.required = parts
        self.parts = {}
        self.disputed = False

    def add(self, index, available, fingerprint):
        if not fingerprint or type(index) != int or not 1 <= index <= self.required:
            raise ValueError("invalid part")
        if index in self.parts and self.parts[index][1] != fingerprint:
            self.disputed = True
            raise ValueError("conflicting part")
        self.parts.setdefault(index, (utc(available), fingerprint))

    def usable(self, at):
        at = utc(at)
        age = at - (self.issue or self.first_seen)
        return (
            not self.disputed
            and len(self.parts) == self.required
            and self.first_seen <= at
            and all(t <= at for t, _ in self.parts.values())
            and timedelta(0) <= age <= timedelta(hours=6)
        )


SUPPORT = {
    "wind10": ("m/s", 10, "mean"),
    "hub_wind": ("m/s", 100, "mean"),
    "gust": ("m/s", 10, "maximum"),
    "rain": ("mm", None, "sum"),
    "radiation": ("W/m2", None, "mean"),
}


def normalize(variable, value, unit, height, period):
    if variable not in SUPPORT or SUPPORT[variable][1:] != (height, period):
        raise ValueError("invalid forecast conventions")
    conversion = unit == "km/h" and SUPPORT[variable][0] == "m/s"
    if not conversion and unit != SUPPORT[variable][0]:
        raise ValueError("invalid forecast unit")
    if value is None:
        return None
    try:
        n = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError("invalid forecast") from exc
    if not n.is_finite() or n < 0:
        raise ValueError("invalid forecast")
    return n / Decimal("3.6") if conversion else n


class Assembly(Run):
    """Assemble already normalized, site-bound hourly fixture parts."""

    def __init__(self, identity, origin, model, site, first_seen, issued, parts, *, revision=1):
        super().__init__(identity, first_seen, issued, parts)
        if (
            not model
            or site not in SITES
            or (self.issue and self.issue > self.first_seen)
            or type(revision) is not int
            or revision < 1
        ):
            raise ValueError("unverified forecast metadata")
        self.origin, self.model, self.site, self.revision = origin, model, site, revision
        self.inferred = self.issue is None
        self.available_at = None
        self.hours = {}
        self.proofs = {}
        self.submissions = {}
        self.rejected = []
        self._seal = self._fingerprint()

    def _fingerprint(self):
        return version(
            (
                self.site,
                self.model,
                self.id,
                self.first_seen,
                self.issue,
                self.revision,
                self.required,
                self.available_at,
            ),
            [
                self.parts,
                self.proofs,
                self.rejected,
                [(s, t, v) for (s, t), v in self.hours.items()],
            ],
        )

    def intact(self):
        return self._seal == self._fingerprint()

    def add(self, index, submission, rows, proof):
        if not self.intact():
            raise PermissionError
        self.origin.verify(proof, json.dumps(rows).encode())
        if (
            self.disputed
            or not submission
            or type(index) is not int
            or not 1 <= index <= self.required
            or proof.at < self.first_seen
        ):
            raise ValueError("invalid part")
        content = version(index, rows)
        if index in self.parts:
            if self.parts[index][1] != content or self.submissions[index] != submission:
                self.disputed = True
                raise ValueError("conflicting part")
            return
        if submission in self.submissions.values():
            self.disputed = True
            raise ValueError("conflicting submission")
        updates = {}
        for row in rows:
            start = utc(row["start"])
            key = row["site"], start
            if (
                row["site"] != self.site
                or start.minute
                or start.second
                or start.microsecond
                or key in self.hours
                or key in updates
            ):
                self.disputed = True
                raise ValueError("invalid or duplicate site hour")
            updates[key] = {}
            for var, args in SUPPORT.items():
                try:
                    support = row.get("support", {}).get(var, args)
                    quality = row.get("quality", {}).get(var, "original-valid")
                    if (
                        not isinstance(support, (list, tuple))
                        or len(support) != 3
                        or quality != "original-valid"
                    ):
                        raise ValueError("unverified forecast support")
                    updates[key][var] = normalize(var, row.get(var), *support)
                except (ValueError, AttributeError):
                    updates[key][var] = None
                    self.rejected.append((index, start, var))
        super().add(index, proof.at, content)
        self.hours.update(updates)
        self.proofs[index] = proof
        self.submissions[index] = submission
        if len(self.parts) == self.required:
            self.available_at = max(t for t, _ in self.parts.values())
        self._seal = self._fingerprint()

    def usable(self, at):
        for item in self.proofs.values():
            self.origin.verify(item)
        return bool(self.available_at and self.available_at <= utc(at) and super().usable(at))

    def stage(self, db):
        for item in self.proofs.values():
            self.origin.verify(item)
        entries = [
            (
                self.id,
                self.origin.provider,
                self.origin.revision,
                self.model,
                self.site,
                self.issue,
                self.first_seen,
                i,
                self.required,
                self.submissions[i],
                fingerprint,
                t,
                self.available_at,
                self.disputed,
            )
            for i, (t, fingerprint) in self.parts.items()
        ]
        if entries:
            db.executemany(
                "insert into raw.run_parts values (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", entries
            )


def choose(runs, at):
    eligible = [r for r in runs if r.usable(at)]
    if not eligible:
        return None
    if len({(r.site, r.model, r.origin.provider) for r in eligible}) != 1:
        raise ValueError("incompatible runs")

    def key(r):
        return r.issue or r.first_seen, r.first_seen, r.revision

    best = max(eligible, key=key)
    if any(key(r) == key(best) and (r.id != best.id or r.hours != best.hours) for r in eligible):
        raise ConnectionError("disputed provider order")
    return best
