"""Append differences between complete, ordered site histories on the writer only."""

import json

from services.calendar import utc
from services.read.versions import version


def reconcile(db, site, history, inputs, detected_at):
    """Keep the original display. Replaying a revision in force writes nothing."""
    current = {}
    for identity, case, kind, effective, state, confidence, rule, opened, revision in db.execute(
        """select identity,case_id,detector,effective_at,state,sensor_confidence,rule_version,open_end,revision
           from raw.transitions where site=?
           qualify row_number() over (partition by identity order by sequence desc)=1""",
        [site],
    ).fetchall():
        current[identity] = (case, kind, effective, state, confidence, rule, opened, revision)
    target = {}
    for change in history:
        effective = utc(change["at"]).replace(tzinfo=None)
        case = site + "/" + change["case_id"]
        key = version((site, case, change["type"]), [effective, change["state"]])
        target[key] = (
            case,
            change["type"],
            effective,
            change["state"],
            change["sensor_confidence"],
            change["rule_version"],
            utc(change["open_end"]).replace(tzinfo=None),
        )
    sequence = db.sql("select coalesce(max(sequence),0) from raw.transitions").fetchone()[0]
    batch = []
    for key in sorted(current.keys() | target.keys()):
        was = current.get(key)
        if key in target:
            case, kind, effective, state, confidence, rule, opened = target[key]
            if was and was[:-1] == target[key]:
                continue
        else:
            case, kind, effective, state, confidence, rule, opened, _ = was
            if state == "withdrawn":
                continue
            state = "withdrawn"
        previous = was[-1] if was else None
        revision = version((inputs, key, previous), (state, confidence, rule, opened))
        evidence = json.dumps(
            {"inputs": inputs, "effective": effective.isoformat() + "Z", "state": state}
        )
        sequence += 1
        batch.append(
            (
                site,
                case,
                kind,
                effective,
                state,
                revision,
                evidence,
                key,
                previous,
                utc(detected_at),
                sequence,
                confidence,
                rule,
                opened,
            )
        )
    if batch:
        db.executemany("insert into raw.transitions values (?,?,?,?,?,?,?,?,?,?,?,?,?,?)", batch)
    return len(batch)
