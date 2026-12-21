"""Scoped generation at one due interval, with independent transport evidence."""

from datetime import UTC

from services.calendar import GRACE, MADRID, STEP, utc
from services.config.sites import SITES
from services.read.versions import version


def _previous(db, sites, end):
    rows = db.execute(
        """select site,slot_end,power_mw from fct_slots
           where site in (select unnest(?)) and slot_end < ?
             and power_mw is not null and not coalesce(disputed,false)
           qualify row_number() over(partition by site order by slot_end desc)=1""",
        [sites, end],
    ).fetchall()
    return {site: (at, mw) for site, at, mw in rows}


def _outdated(rows):
    if not rows:
        return {"mw": None, "end": None, "label": "No previous reading"}
    last = max(at for at, _ in rows)
    return {
        "mw": sum(mw for at, mw in rows if at == last),
        "end": last.replace(tzinfo=UTC).astimezone(MADRID),
        "label": "Outdated",
    }


def _unreported(evidence, site, landed, assessed, end, processing, absence):
    if evidence is not None:
        state = evidence.states[site]
        accepted = evidence.accepted[site]
        if accepted and accepted <= landed.keys() and all(landed[a] for a in accepted):
            return "Unavailable" if site in evidence.reconciled else "Delayed"
        return state
    if processing:
        return "Processing"
    if assessed < end + GRACE:
        return "Awaiting report"
    return "Unavailable" if absence else "Delayed"


def overview(db, sites, evidence=None, *, target=None, as_of=None):
    """The trusted caller supplies the authorized population and target slot."""
    sites = sorted(set(sites))
    if not sites or not set(sites) <= SITES.keys():
        raise PermissionError
    if target is not None and evidence is None:
        end = utc(target).replace(tzinfo=None)
    elif evidence is None:
        end = db.execute(
            "select max(slot_end) from fct_slots where site in (select unnest(?))", [sites]
        ).fetchone()[0]
    else:
        if not set(sites) <= evidence.states.keys():
            raise ConnectionError("incomplete monitor scope")
        end = evidence.end.replace(tzinfo=None)
    slots = db.execute(
        """select site,power_mw,disputed,processing,absence_proven,assessed_at from fct_slots
           where slot_end=? and site in (select unnest(?)) order by site""",
        [end, sites],
    ).fetchall()
    if [r[0] for r in slots] != sites:
        raise ConnectionError("incomplete expected grid")
    staged = {site: {} for site in sites}
    if evidence is not None or any(s[1] is None for s in slots):
        for site, attempt, reason in db.execute(
            """select site,attempt_id,rejection from stg_receipts
               where slot_end=? and site in (select unnest(?))""",
            [end, sites],
        ).fetchall():
            staged[site][attempt] = reason
    history = _previous(db, sites, end) if any(s[1] is None or s[2] for s in slots) else {}
    details = []
    powers = []
    for site, mw, disputed, processing, absence, assessed in slots:
        pending = False
        if disputed or "ambiguous identity" in staged[site].values():
            state, mw = "Delayed", None
        elif mw is not None:
            state = "Reported"
            powers.append(mw)
            pending = bool(evidence and evidence.accepted[site] - staged[site].keys())
        else:
            # A timer can end the wait. Only reconciled evidence proves absence.
            if as_of is not None and evidence is None:
                assessed = max(assessed, utc(as_of).replace(tzinfo=None))
            state = _unreported(evidence, site, staged[site], assessed, end, processing, absence)
        previous = (
            _outdated([history[site]] if site in history else [])
            if state == "Unavailable"
            else None
        )
        details.append(
            {
                "site": site,
                "status": state,
                "mw": mw,
                "pending_revision": pending,
                "previous": previous,
                **(
                    {"reason": "invalid power"}
                    if state == "Unavailable" and "invalid power" in staged[site].values()
                    else {}
                ),
            }
        )

    states = {d["status"] for d in details}
    if powers:
        status = "Complete" if len(powers) == len(sites) else "Partial"
    else:
        status = next(
            (s for s in ("Delayed", "Processing", "Awaiting report") if s in states), "No data"
        )
    end_utc = end.replace(tzinfo=UTC)
    return {
        "status": status,
        "mw": sum(powers) if powers else None,
        "reported": len(powers),
        "expected": len(sites),
        "start": (end_utc - STEP).astimezone(MADRID),
        "end": end_utc.astimezone(MADRID),
        "sites": details,
        "previous": _outdated(list(history.values())) if status == "No data" else None,
        "missing": [d["site"] for d in details if d["status"] == "Unavailable"],
        "processing": [d["site"] for d in details if d["status"] == "Processing"],
        "delayed": [d["site"] for d in details if d["status"] == "Delayed"],
    }


class MonitoredOverview:
    """Bind the existing Reader to one interval and a trusted warehouse revision source."""

    def __init__(self, db, monitor, clock, warehouse_revision):
        self.db = db
        self.monitor = monitor
        self.clock = clock
        self.warehouse_revision = warehouse_revision

    def revision(self, sites):
        state = self.monitor.snapshot()
        if not set(sites) <= state.states.keys():
            raise ConnectionError("incomplete monitor scope")
        scoped = [
            (s, state.states[s], sorted(state.accepted[s]), s in state.reconciled) for s in sites
        ]
        return version((state.end, self.warehouse_revision(sites)), scoped)

    def deadline(self, sites):
        grace = self.monitor.snapshot().end + GRACE
        return grace if utc(self.clock()) < grace else None

    def select(self, action, sites):
        if action != "generation_overview":
            raise PermissionError
        return overview(self.db, sites, self.monitor.snapshot())
