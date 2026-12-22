"""Authorized decisions for the bounded synthetic warehouse.

Only the trusted writer calls refresh after a committed input change. The pilot
holds a private, read-only snapshot for every decision until the next refresh.
"""

from collections import defaultdict
from copy import deepcopy
from decimal import Decimal
from threading import RLock

import duckdb

from services.calendar import GRACE, MADRID, STEP, utc
from services.config.sites import SITES
from services.read.maintenance import Schedule
from services.read.overview import overview
from services.read.query import Reader
from services.read.requests import Admission
from services.read.solar import ranked
from services.read.versions import version
from services.read.warehouse import explain, local, records, to_slot
from services.summary.deadlines import midnight, weather_expiry
from services.summary.publish import Cache


def energy(db, sites, filters, now):
    """Use UTC hour keys, including both repeated Madrid hours."""
    today = now.astimezone(MADRID).date()
    first = filters.get("from_day", today)
    last = filters.get("to_day", first)
    grain = filters.get("grain", "day")
    rows = db.execute(
        """select local_day, case when ? then date_trunc('hour',slot_start) end,
          sum(power_mw),sum(reported),count(*)
          from fct_slots where site in (select unnest(?)) and local_day between ? and ?
          and slot_end<=? group by 1,2 order by 1,2""",
        [grain == "hour", list(sites), first, last, now.replace(tzinfo=None)],
    ).fetchall()
    return [
        {
            "start": local(hour) if grain == "hour" else day,
            "grain": grain,
            "status": "Complete" if n == count else "Partial" if n else "No data",
            "energy_mwh": mw / 12 if mw is not None else None,
            "reported": n,
            "expected": count,
            "coverage_percent": Decimal(n * 100) / count,
            "missing": count - n,
        }
        for day, hour, mw, n, count in rows
    ]


class Pilot:
    def __init__(
        self,
        db,
        grants,
        audit,
        *,
        admission=None,
        plan=None,
        notices=None,
        source_limits=None,
        wind=None,
        outlook=None,
    ):
        self.db = db
        self.clock = grants.clock
        self.lock = RLock()
        self.plan = plan or Schedule()
        self.notices = notices
        self.source_limits = {s: utc(limit) for s, limit in (source_limits or {}).items()}
        self.history = {}
        self.snapshot = None
        self.refresh()
        self.reader = Reader(
            grants,
            self.select,
            Cache(),
            audit,
            self.revision,
            self.deadline,
            admission=admission or Admission(),
            wind=wind,
            outlook=outlook,
        )

    def close(self):
        with self.lock:
            if self.snapshot is not None:
                self.snapshot.close()
                self.snapshot = None

    def refresh(self, plan=None):
        """Take one DB transaction, then swap complete inputs and schedule together."""
        with self.lock:
            schedule = self.plan if plan is None else plan
            self.available = False
            candidate = duckdb.connect(":memory:", config={"threads": 1})
            try:
                self.db.begin()
                try:
                    rows = records(self.db, list(SITES))
                    # Site is the first revision key. Keep a fixed projection and exact decimals.
                    grid = self.db.execute(
                        """select site,slot_end,slot_start,local_day,rating_mw,factor,technology,
                           sun_elevation,maintenance,assessed_at,absence_proven,processing,
                           slot_id,power_mw,disputed,received_at,reported
                           from fct_slots order by site,slot_end"""
                    )
                    schema = grid.description
                    slots = grid.fetchall()
                    attempts = self.db.sql(
                        "select site,slot_end,attempt_id,rejection from stg_receipts"
                    ).fetchall()
                    self.db.commit()
                except Exception:
                    self.db.rollback()
                    raise
                candidate.execute("set TimeZone='UTC'")
                candidate.execute(
                    "create table stg_receipts(site varchar,slot_end timestamp,attempt_id varchar,rejection varchar)"
                )
                if attempts:
                    candidate.executemany("insert into stg_receipts values (?,?,?,?)", attempts)
                candidate.execute(
                    """create table fct_slots(
                       site varchar,slot_end timestamp,slot_start timestamp,local_day date,
                       rating_mw decimal(12,5),factor decimal(9,6),technology varchar,
                       sun_elevation double,maintenance boolean,assessed_at timestamp,
                       absence_proven boolean,processing boolean,slot_id varchar,
                       power_mw decimal(28,12),disputed boolean,received_at timestamp,reported integer)"""
                )
                if schema != candidate.execute("select * from fct_slots limit 0").description:
                    raise ConnectionError("incompatible slot schema")
                if not slots:
                    raise ConnectionError("empty slot grid")
                candidate.executemany(
                    "insert into fct_slots values (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", slots
                )
                by_site = defaultdict(list)
                for row in slots:
                    by_site[row[0]].append(row)
                identities = {
                    s: version(
                        s, [by_site[s], rows.get(s), [w for w in schedule.records if w.site == s]]
                    )
                    for s in by_site
                }
                for s in by_site:
                    if SITES[s]["tech"] == "solar" and len(rows.get(s, ())) != len(by_site[s]):
                        raise ConnectionError("incomplete solar inputs")
            except Exception:
                candidate.close()
                raise
            self.close()
            self.snapshot, self.rows, self.identities, self.plan = (
                candidate,
                rows,
                identities,
                schedule,
            )
            self.available = True

    def revision(self, sites):
        with self.lock:
            if (
                not self.available
                or self.snapshot is None
                or any(s not in self.identities for s in sites)
            ):
                raise ConnectionError("unverified warehouse snapshot")
            expired = {
                s
                for s in sites
                if s in self.source_limits and utc(self.clock()) >= self.source_limits[s]
            }
            if expired:
                self.history = {key: r for key, r in self.history.items() if key[0] not in expired}
                raise ConnectionError("source retention expired")
            notice = ()
            if self.notices:
                notice = self.notices.version(sites)
                if self.notices.blocked(sites):
                    raise ConnectionError("integrity review pending")
            return version(notice, [(s, self.identities[s]) for s in sites])

    def deadline(self, sites):
        with self.lock:
            now = utc(self.clock())
            slot = now.replace(minute=now.minute // 5 * 5, second=0, microsecond=0)
            deadlines = [slot + STEP, midnight(now), self.plan.deadline(sites, now)]
            deadlines.extend(self.source_limits[s] for s in sites if s in self.source_limits)
            for site in sites:
                for x in reversed(self.rows.get(site, ())):
                    if local(x["slot_end"]) <= now:
                        if x["measured"]:
                            deadlines.append(weather_expiry(local(x["measured"])))
                        if x["exclusion"] == "awaiting":
                            deadlines.append(utc(local(x["slot_end"])) + GRACE)
                        break
            return min(t for t in deadlines if t and t > now)

    def select(self, action, scope, filters=None):
        with self.lock:
            self.revision(scope)
            filters = filters or {}
            sites = tuple(
                s
                for s in scope
                if "technology" not in filters or SITES[s]["tech"] == filters["technology"]
            )
            if not sites:
                raise PermissionError
            now = utc(self.clock())
            end = filters.get("end", now)
            if end > now:
                raise ValueError("future measurement")
            if action == "generation_energy":
                return energy(self.snapshot, sites, filters, now)
            if action == "generation_overview":
                target = end.replace(minute=end.minute // 5 * 5, second=0, microsecond=0)
                return overview(self.snapshot, sites, target=target, as_of=now)
            if action != "solar_investigations":
                raise PermissionError
            if "evidence" in filters:
                row = self.history.get((sites[0], filters["evidence"]))
                if row is None or "end" in filters:
                    raise PermissionError
                return [deepcopy(row) | {"historical": True}]
            return self.investigations(sites, end)

    def investigations(self, sites, now):
        inputs = {}
        results = {}
        for site in sites:
            rows = []
            for x in self.rows[site]:
                end = utc(local(x["slot_end"]))
                if end > now:
                    break
                if x["exclusion"] == "awaiting" and now >= end + GRACE:
                    x = x | {
                        "exclusion": "missing" if x["absence_proven"] else "delayed",
                        "assessed_at": (end + GRACE).replace(tzinfo=None),
                    }
                rows.append(x)
            if not rows:
                raise ConnectionError("no verified interval")
            inputs[site] = rows
            slots = [to_slot(x) for x in rows]
            timers = []
            # Repeated use of the same sample does not extend its lifetime.
            for i, x in enumerate(rows):
                if not x["measured"]:
                    continue
                expires = weather_expiry(local(x["measured"]))
                until = utc(slots[i + 1].assessed_at) if i + 1 < len(rows) else now
                if utc(slots[i].assessed_at) < expires <= min(until, now):
                    timers.append((expires, ("outdated",)))
            results[site] = self.plan.evaluate(site, slots, now, interruptions=timers)

        items = ranked(results)
        if len(sites) == 1 and not items:
            items = [{"site": sites[0], "group": None, "warnings": []}]
        for item in items:
            site = item["site"]
            rows = inputs[site]
            explain(item, rows)
            c = item["calculation"]
            active = any(w.start <= now < w.end for w in self.plan.current((site,), now))
            overlaps = self.plan.overlaps(site, c["slot_end"], now)
            if active or overlaps:
                c.update(
                    maintenance_active=active, exclusion="maintenance", shortfall_fraction=None
                )
            if c["observed_at"] and weather_expiry(c["observed_at"]) <= now:
                c.update(exclusion="outdated", shortfall_fraction=None)
            item["history"] = results[site].history
            item["interval_status"] = overview(
                self.snapshot, [site], target=c["slot_end"], as_of=now
            )["sites"][0]
            for w in item["warnings"]:
                if w["pending_since"]:
                    w["pending_minutes"] = int(
                        (now - utc(w["pending_since"])).total_seconds() // 60
                    )
                if w["type"] == "frozen":
                    w["sensor_confidence"] = w["confidence"]
                if w["reasons"] and w["type"] == "shortfall":
                    w["shortfall"] = None
            ref = version(site, item)
            c["evidence"] = ref
            self.history[site, ref] = deepcopy(item)
        return items
