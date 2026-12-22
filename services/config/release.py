"""Validated, effective-dated control bundles for the isolated dbt warehouse."""

import csv
from decimal import Decimal, InvalidOperation

from services.config.sites import ROOT, SITES, STATIONS, primary
from services.read.solar import Rules

COUNTS = (
    "opening_readings",
    "shortfall_recovery_readings",
    "consecutive_readings",
    "meter_recovery_readings",
)
FRACTIONS = ("min_expected_fraction", "opening_shortfall_fraction", "recovery_shortfall_fraction")
RADIATION = ("min_radiation_range_w_m2", "alert_w_m2")
FIELDS = ("station", "factor", *COUNTS, *FRACTIONS, *RADIATION)


def defaults(site):
    if site not in SITES or SITES[site]["tech"] != "solar":
        raise ValueError("solar site required")
    with (ROOT / "analytics/seeds/anomaly_rules.csv").open(newline="") as stream:
        row = next(
            r for r in csv.DictReader(stream) if r["version"] == "v1" and r["technology"] == "solar"
        )
    return {
        "station": primary(site, SITES[site]["since"]),
        "factor": SITES[site]["performance_factor"],
        **{k: int(row[k]) for k in COUNTS},
        **{k: row[k] for k in (*FRACTIONS, *RADIATION)},
    }


def number(value, places):
    try:
        n = Decimal(str(value))
        if not n.is_finite() or n <= 0 or n.as_tuple().exponent < -places:
            raise ValueError("invalid setting")
        return n
    except InvalidOperation as exc:
        raise ValueError("invalid decimal") from exc


class ReleaseGate:
    def __init__(self, reviewers, publisher, *, db=None):
        self.reviewers = frozenset(reviewers)
        self.publisher = publisher
        self.db = db
        self.held = False

    def validate(self, actor, author, reviewer, scope, settings):
        if (
            self.held
            or not self.publisher
            or actor != self.publisher
            or actor in (author, reviewer)
            or reviewer not in self.reviewers
        ):
            raise PermissionError
        if (
            scope not in SITES
            or SITES[scope]["tech"] != "solar"
            or set(settings) != set(FIELDS)
            or settings["station"] not in STATIONS
        ):
            raise ValueError("incomplete or unknown settings")
        if number(settings["factor"], 6) > 1 or number(settings["min_expected_fraction"], 9) > 1:
            raise ValueError("invalid fraction")
        Rules(
            open_n=settings["opening_readings"],
            open_at=number(settings["opening_shortfall_fraction"], 9),
            recover_n=settings["shortfall_recovery_readings"],
            recover_below=number(settings["recovery_shortfall_fraction"], 9),
            meter_n=settings["consecutive_readings"],
            meter_range=number(settings["min_radiation_range_w_m2"], 6),
            meter_recover_n=settings["meter_recovery_readings"],
        )
        number(settings["alert_w_m2"], 6)

    def commit(self, event, settings, audit):
        if self.db is None:
            audit(event)
            return
        db = self.db
        db.begin()
        try:
            head = db.execute(
                "select revision from raw.releases where site=? order by since desc limit 1",
                [event["scope"]],
            ).fetchone()
            if self.held or (head[0] if head else None) != event["previous"]:
                raise PermissionError
            # Keep each reviewed setting bound to its name across warehouse layout changes.
            values = {k: event[k] for k in ("scope", "release", "previous", "since", "until")}
            values.update({k: settings[k] for k in FIELDS})
            db.execute(
                """insert into raw.releases by name select
                   $scope as site, $release as revision, $previous as parent,
                   $since as since, $until as until_at, $station as station, $factor as factor,
                   $opening_readings as opening_readings,
                   $shortfall_recovery_readings as shortfall_recovery_readings,
                   $consecutive_readings as consecutive_readings,
                   $meter_recovery_readings as meter_recovery_readings,
                   $min_expected_fraction as min_expected_fraction,
                   $opening_shortfall_fraction as opening_shortfall_fraction,
                   $recovery_shortfall_fraction as recovery_shortfall_fraction,
                   $min_radiation_range_w_m2 as min_radiation_range_w_m2,
                   $alert_w_m2 as alert_w_m2""",
                values,
            )
            audit(event)
            db.commit()
        except Exception:
            db.rollback()
            raise
