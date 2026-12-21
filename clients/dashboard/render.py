"""Self-contained, scoped snapshot of the offline simulation. No network access."""

from html import escape
from pathlib import Path

from services.calendar import MADRID


def show(value, unit=""):
    if value is None:
        return "—"
    return escape(f"{value:.3f}".rstrip("0").rstrip(".") + unit)


def when(value):
    return value.astimezone(MADRID).strftime("%H:%M %z") if value else "—"


def warning(w):
    if w["type"] == "shortfall":
        name = "Solar underperformance"
        value = show(w["shortfall"] * 100, "% below expected")
        rule = "shortfall below " + show(w["below"] * 100, "%")
    else:
        name = "Suspected frozen sensor"
        value = show(w["frozen_mw"], " MW") + " · " + escape(w["confidence"]) + " confidence"
        rule = "different from " + show(w["frozen_mw"], " MW")
    state = "Pending reassessment" if w["state"] == "pending" else "Active"
    note = ""
    if w["pending_since"]:
        note = (
            f"<p>Pending since {when(w['pending_since'])} · "
            + escape(", ".join(w["reasons"]))
            + f" · Last valid assessment {when(w['last_valid_assessment_at'])}</p>"
        )
    return f"""<section><span class="state">{state}</span>
    <h3>{name}</h3><b>{value}</b> · {w["duration_minutes"]} min
    {note}<p>Recovery {w["progress"]} of {w["required"]} · {rule}</p>
    <p>{escape(w["next_action"])} · {when(w["next_assessment_at"])}</p></section>"""


def card(row):
    x = row["calculation"]
    station = x.get("station", {})
    items = [
        ("Measurement end", when(x.get("slot_end"))),
        ("Weather", escape(str(station.get("name", "—"))) + " · " + when(x.get("observed_at"))),
        ("Radiation", show(x.get("radiation_w_m2"), " W/m²")),
        ("Rated power", show(x.get("rating_mw"), " MW")),
        ("Performance factor", show(x.get("factor"))),
        ("Uncapped estimate", show(x.get("uncapped_mw"), " MW")),
        ("Expected power", show(x.get("expected_mw"), " MW")),
        ("Reported power", show(x.get("actual_mw"), " MW")),
        ("Detector floor", show(x.get("minimum_mw"), " MW")),
        ("Rule", escape(str(x.get("rule_version", "—")))),
    ]
    dl = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in items)
    flags = "".join(
        "<p>Radiation change flagged · " + show(n["delta"], " W/m²") + "</p>"
        for n in row.get("integrity_notices", [])
    )
    reasons = "".join(warning(w) for w in row["warnings"])
    return f"""<article><header><h2>{escape(row["site"])}</h2>
      <span>Group {int(row["group"])}</span></header>{flags}{reasons}
      <details><summary>Calculation and evidence</summary>
      <p>Expected power = rated MW × radiation / 1,000 × factor, capped at rated power.</p>
      <dl>{dl}</dl><p>Evidence {escape(x.get("evidence", "")[:12])}</p></details></article>"""


def previous_reading(previous):
    if not previous:
        return ""
    if previous["end"] is None:
        return "No previous reading · —"
    at = previous["end"].astimezone(MADRID)
    return f"Outdated · {show(previous['mw'], ' MW')} at {at:%d %b %Y %H:%M %z}"


def coverage(overview):
    rows = overview.get("sites", [])
    if not rows:
        return ""
    label = escape(overview["status"])
    details = []
    for row in rows:
        name = escape(row["site"])
        status = escape(row["status"])
        value = show(row["mw"], " MW") if row["mw"] is not None else "—"
        note = previous_reading(row.get("previous"))
        if row.get("pending_revision"):
            note = "Revision pending"
        details.append(
            f"<li><b>{name}</b><span>{status}</span><b>{value}</b>"
            + (f"<small>{note}</small>" if note else "")
            + "</li>"
        )
    previous = previous_reading(overview.get("previous"))
    if previous:
        previous = f"<p>Last portfolio total · {previous}</p>"
    expanded = (
        " open" if label != "Complete" or any(r.get("pending_revision") for r in rows) else ""
    )
    return f"""<details class="coverage"{expanded}>
    <summary>Site coverage · {label}</summary>{previous}
    <ul>{"".join(details)}</ul></details>"""


def snapshot(result):
    css = Path(__file__).with_name("overview.css").read_text()
    overview = result.get("overview", {})
    energy = result.get("energy", [])
    rows = result["value"]
    content = "".join(card(r) for r in rows) or "<p>No open investigations.</p>"
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
    <title>Solar investigations · Simulation</title><style>{css}</style>
    <main><div class="top">REI / Portfolio operations <span>Simulation · Offline snapshot</span></div>
    <h1>Solar investigations</h1>
    <p>Assigned sites · {escape(", ".join(result.get("scope", [])))} · Europe/Madrid · {when(overview.get("end"))}</p>
    <div class="metrics"><div>Reported power<strong>{show(overview.get("mw"), " MW")}</strong></div>
    <div>Sites reporting<strong>{int(overview.get("reported", 0))} / {int(overview.get("expected", 0))}</strong></div>
    <div>Energy in fixture<strong>{show(energy[0]["energy_mwh"], " MWh") if energy else "—"}</strong></div>
    <div>Plants to review<strong>{len(rows)}</strong></div></div>
    {coverage(overview)}
    <div class="cards">{content}</div>
    <footer>Simulated generation and weather fixtures · No equipment control · {escape(result.get("version", "")[:12])}</footer>
    </main></html>"""
