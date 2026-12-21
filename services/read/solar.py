"""Replay ordered, canonical slot evidence into independent solar warning histories."""

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal as D

from services.calendar import STEP, utc


@dataclass(frozen=True)
class Rules:
    open_n: int = 3
    open_at: D = D(".20")
    recover_n: int = 2
    recover_below: D = D(".10")
    meter_n: int = 6
    meter_range: D = D(200)
    meter_recover_n: int = 1

    def __post_init__(self):
        if (
            any(
                type(n) is not int or n < 1
                for n in (self.open_n, self.recover_n, self.meter_n, self.meter_recover_n)
            )
            or self.meter_n < 2
            or self.meter_range <= 0
            or not 0 < self.recover_below < self.open_at <= 1
        ):
            raise ValueError("invalid solar settings")


@dataclass(frozen=True)
class Slot:
    end: datetime
    actual: D | None
    expected: D | None
    radiation: D | None
    rating: D = D(10)
    assignment: str = "default"
    reasons: tuple = ()
    version: str = "v1"
    assessed_at: datetime | None = None
    rules: Rules | None = None
    qualifies: bool | None = None
    recovering: bool | None = None
    shared: tuple = ()


@dataclass
class Result:
    warnings: list
    history: list


def assess(slots, rules=Rules(), *, interruptions=()):
    """Input is one site's full measurement-ordered timeline, never raw retries."""
    history = []
    current = {}
    count = 0
    run = []
    previous = None

    def transition(w, state, when, slot=None):
        if w.get("state") == state:
            return
        w["state"] = state
        w["pending_since"] = when if state == "pending" else None
        history.append(
            {
                "type": w["type"],
                "case_id": w["case_id"],
                "state": state,
                "at": when,
                "sensor_confidence": w.get("confidence"),
                "rule_version": slot.version if slot else w["version"],
                "open_end": w["open_end"],
            }
        )

    def pause(at, reasons, affected=("shortfall", "frozen")):
        nonlocal count
        if "shortfall" in affected:
            count = 0
        if "frozen" in affected:
            run.clear()
        for w in current.values():
            if w["type"] not in affected:
                continue
            transition(w, "pending", at)
            if w["type"] == "shortfall":
                w["shortfall"] = None
            w.update(
                progress=0,
                reasons=reasons,
                next_action="Wait for current radiation"
                if "outdated" in reasons
                else "Wait for the next eligible reading",
                next_assessment_at=None if "outdated" in reasons else utc(previous.end) + STEP,
            )

    def opened(kind, slot, duration):
        warning = {
            "type": kind,
            "case_id": f"{kind}/{slot.end.isoformat()}",
            "progress": 0,
            "duration_minutes": duration,
            "open_end": slot.end,
        }
        if kind == "frozen":
            warning["confidence"] = "lower" if slot.actual in (0, slot.rating) else "standard"
        transition(warning, "active", slot.end, slot)
        current[kind] = warning
        return warning

    def resolve(kind, slot):
        transition(current.pop(kind), "resolved", slot.end, slot)

    # Clock-only interruptions live between slots. No synthetic reading, extra
    # recovery credit or rewritten assessment time is introduced by a timer.
    pending = iter(sorted((utc(when), reasons) for when, reasons in interruptions))
    timer = next(pending, None)
    for s in slots:
        at = utc(s.end)
        # An interval ending at maintenance start precedes that interruption.
        evaluated = utc(s.assessed_at) if s.assessed_at else at
        while timer and (
            timer[0] < at or ("maintenance" not in timer[1] and timer[0] <= evaluated)
        ):
            pause(*timer)
            timer = next(pending, None)
        if previous is not None:
            delta = at - utc(previous.end)
            if delta <= STEP * 0 or delta % STEP:
                raise ValueError("unique ordered slots required")
            if delta > STEP:
                pause(utc(previous.end) + STEP, ("gap",))
            old, new = previous.rules or rules, s.rules or rules
            shared_changed = (previous.assignment, previous.rating, previous.shared) != (
                s.assignment,
                s.rating,
                s.shared,
            )
            if shared_changed or (previous.version != s.version and old == new and not s.shared):
                pause(at - STEP, ("settings_change",))
            else:
                if (old.open_n, old.open_at, old.recover_n, old.recover_below) != (
                    new.open_n,
                    new.open_at,
                    new.recover_n,
                    new.recover_below,
                ):
                    pause(at - STEP, ("settings_change",), ("shortfall",))
                if (old.meter_n, old.meter_range, old.meter_recover_n) != (
                    new.meter_n,
                    new.meter_range,
                    new.meter_recover_n,
                ):
                    pause(at - STEP, ("settings_change",), ("frozen",))
        previous = s
        rule = s.rules or rules
        if s.reasons and set(s.reasons) <= {"delayed", "processing", "awaiting"}:
            # Until the missing slot is proven or filled we cannot advance either sequence.
            break
        if (
            s.reasons
            or s.actual is None
            or s.expected is None
            or s.expected <= 0
            or s.radiation is None
        ):
            reasons = s.reasons or (("missing",) if s.actual is None else ("invalid",))
            pause(utc(s.assessed_at) if "missing" in reasons and s.assessed_at else at, reasons)
            continue
        diff = s.expected - s.actual
        shortfall = diff / s.expected
        opening = s.qualifies if s.qualifies is not None else diff >= s.expected * rule.open_at
        recovering = (
            s.recovering if s.recovering is not None else diff < s.expected * rule.recover_below
        )
        short = current.get("shortfall")
        if not short:
            count = count + 1 if opening else 0
            if count >= rule.open_n:
                short = opened("shortfall", s, count * 5)
                count = 0
        else:
            if short["state"] == "active":
                short["duration_minutes"] += 5
            elif not recovering:
                short["duration_minutes"] = 5
                transition(short, "active", at, s)
            short["progress"] = short["progress"] + 1 if recovering else 0
            if short["progress"] >= rule.recover_n:
                resolve("shortfall", s)
                short = None
        if short:
            short.update(
                shortfall=shortfall,
                last_shortfall_fraction=shortfall,
                required=rule.recover_n,
                below=rule.recover_below,
            )

        if run and run[-1].actual != s.actual:
            run.clear()
        run.append(s)
        window = run[-rule.meter_n :]
        span = max(x.radiation for x in window) - min(x.radiation for x in window)
        frozen = len(window) == rule.meter_n and span >= rule.meter_range
        meter = current.get("frozen")
        if meter:
            changed = s.actual != meter["frozen_mw"]
            meter["progress"] = meter["progress"] + 1 if changed else 0
            if meter["progress"] >= rule.meter_recover_n:
                resolve("frozen", s)
                meter = None
            elif not changed:
                if frozen:
                    transition(meter, "active", at, s)
                if meter["state"] == "active":
                    meter["duration_minutes"] = len(run) * 5
        if not meter and frozen:
            meter = opened("frozen", s, len(run) * 5)
            meter.update(
                frozen_mw=s.actual,
                radiation_range=span,
            )
        if meter:
            meter.update(required=rule.meter_recover_n, latest_mw=s.actual)
        for w in current.values():
            w.update(
                last_valid_assessment_at=s.assessed_at or at,
                next_assessment_at=at + STEP,
                reasons=(),
                next_action="Reassess on the next eligible reading",
                version=s.version,
            )
    while timer:
        pause(*timer)
        timer = next(pending, None)
    return Result([current[k] for k in ("shortfall", "frozen") if k in current], history)


def ranked(results):
    def priority(item):
        active = {w["type"]: w for w in item["warnings"] if w["state"] == "active"}
        if "shortfall" in active:
            w = active["shortfall"]
            return 1, -w["shortfall"], -w["duration_minutes"], item["site"]
        if "frozen" in active:
            w = active["frozen"]
            return 2, w["confidence"] == "lower", -w["duration_minutes"], item["site"]
        return 3, min(w["pending_since"] for w in item["warnings"]), 0, item["site"]

    rows = [{"site": site, "warnings": r.warnings} for site, r in results.items() if r.warnings]
    for row in rows:
        row["group"] = priority(row)[0]
    return sorted(rows, key=priority)
