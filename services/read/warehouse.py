"""Local read port. Scope comes from Grants, never from SQL or a client filter."""

from datetime import UTC
from decimal import Decimal

from services.calendar import MADRID
from services.config.sites import SITES, STATIONS
from services.read.overview import overview
from services.read.solar import Rules, Slot, assess, ranked
from services.read.versions import version


def local(dt):
    return dt.replace(tzinfo=UTC).astimezone(MADRID) if dt else None


def records(db, sites):
    if not sites or not set(sites) <= SITES.keys():
        raise PermissionError
    cursor = db.execute(
        "select * from int_anomalies where site in (select unnest(?)) order by site,slot_end",
        [list(sites)],
    )
    names = [x[0] for x in cursor.description]
    grouped = {}
    for row in cursor.fetchall():
        x = dict(zip(names, row, strict=True))
        # Seed thresholds are integral. Reviewed overrides support decimals.
        # Keep equal thresholds identical in evidence and revision comparisons.
        threshold = x["min_radiation_range_w_m2"]
        if threshold is not None and threshold == int(threshold):
            x["min_radiation_range_w_m2"] = int(threshold)
        previous = grouped.setdefault(x["site"], [])
        if previous and previous[-1]["slot_end"] == x["slot_end"]:
            raise ConnectionError("ambiguous sample or assignment")
        previous.append(x)
    return grouped


def to_slot(x):
    rules = Rules(
        open_n=x["opening_readings"],
        open_at=x["open_fraction"],
        recover_n=x["shortfall_recovery_readings"],
        recover_below=x["recover_fraction"],
        meter_n=x["consecutive_readings"],
        meter_range=Decimal(str(x["min_radiation_range_w_m2"])),
        meter_recover_n=x["meter_recovery_readings"],
    )
    return Slot(
        local(x["slot_end"]),
        x["power_mw"],
        x["expected_mw"],
        x["radiation"],
        x["rating_mw"],
        x["assignment"],
        (x["exclusion"],) if x["exclusion"] else (),
        x["rule_version"],
        local(x["assessed_at"]),
        rules,
        x["qualifies"],
        x["recovering"],
        (x["station"], x["factor"], x["minimum_mw"]),
    )


def evaluate(rows):
    return assess([to_slot(x) for x in rows])


def portfolio(conn, sites):
    grouped = records(conn, sites)
    items = ranked({site: evaluate(rows) for site, rows in grouped.items()})
    for item in items:
        explain(item, grouped[item["site"]])
    return items


def explain(item, rows):
    site = item["site"]
    x = rows[-1]
    s = to_slot(x)
    station = STATIONS.get(x["station"], {})
    item["calculation"] = {
        "slot_end": s.end,
        "assessed_at": s.assessed_at,
        "station": {k: station.get(k) for k in ("name", "provider", "external_id")},
        "observed_at": local(x["measured"]),
        "radiation_w_m2": s.radiation,
        "rating_mw": s.rating,
        "factor": x["factor"],
        "minimum_mw": x["minimum_mw"],
        "daylight": x["sun_elevation"] > 0 if x["sun_elevation"] is not None else None,
        "uncapped_mw": x["uncapped_mw"],
        "expected_mw": s.expected,
        "actual_mw": s.actual,
        "shortfall_fraction": None if s.reasons else (s.expected - s.actual) / s.expected,
        "rule_version": s.version,
        "evidence": version(site, rows),
        "exclusion": x["exclusion"],
    }
    item["integrity_notices"] = (
        [{"reason": "radiation_change", "delta": x["delta_w_m2"]}] if x["suspicious"] else []
    )
    for warning in item["warnings"]:
        warning["case_id"] = site + "/" + warning["case_id"]
    return item


def select(conn, action, sites):
    if not sites:
        raise PermissionError
    if action == "solar_investigations":
        return portfolio(conn, sites)
    if action == "generation_overview":
        return overview(conn, sites)
    if action == "generation_energy":
        rows = conn.execute(
            """select local_day,sum(power_mw),sum(reported),count(*)
              from fct_slots where site in (select unnest(?)) group by local_day order by local_day""",
            [list(sites)],
        ).fetchall()
        return [
            {
                "day": d,
                "energy_mwh": m / 12 if m is not None else None,
                "reported": r,
                "expected": n,
            }
            for d, m, r, n in rows
        ]
    raise PermissionError
