"""Self-contained, scoped snapshot of the offline simulation. No network access."""

from base64 import b64encode
from hashlib import sha256
from html import escape
from pathlib import Path

from clients.dashboard.planning import planning
from clients.dashboard.site_map import icon, nearby_places, site_map
from services.calendar import MADRID
from services.config.sites import SITES


def show(value, unit=""):
    if value is None:
        return "—"
    return escape(f"{value:.3f}".rstrip("0").rstrip(".") + unit)


def when(value):
    return value.astimezone(MADRID).strftime("%H:%M %z") if value else "—"


REASONS = {
    "outdated": "Insufficient current weather data",
    "maintenance": "Maintenance",
    "missing": "Generation unavailable",
    "invalid": "Invalid or missing weather",
    "night": "Night",
    "low_light": "Expected output below the minimum",
    "unknown_daylight": "Daylight unknown",
    "awaiting": "Awaiting report",
    "delayed": "Processing delayed",
    "processing": "Processing",
}


def difference(fraction):
    if fraction is None:
        return "Assessment paused"
    if not fraction:
        return "On target"
    return show(abs(fraction) * 100, "%") + (
        " below expected" if fraction > 0 else " above expected"
    )


def warning(w):
    if w["type"] == "shortfall":
        name = "Solar underperformance"
        value = difference(w["shortfall"])
        if w["shortfall"] is None:
            value = (
                "Historical · "
                + difference(w["last_shortfall_fraction"])
                + " at "
                + when(w["last_valid_assessment_at"])
            )
        rule = "shortfall below " + show(w["below"] * 100, "%")
    else:
        name = "Suspected frozen sensor"
        value = show(w["frozen_mw"], " MW") + " · " + escape(w["confidence"]) + " confidence"
        value += (
            "<p>Radiation range "
            + show(w["radiation_range"], " W/m²")
            + " · Latest eligible reading "
            + show(w["latest_mw"], " MW")
            + "</p>"
        )
        if w["confidence"] == "lower":
            value += (
                "<p>"
                + (
                    "The plant may have stopped generating."
                    if not w["frozen_mw"]
                    else "The plant may have reached its output limit."
                )
                + "</p>"
            )
        rule = "different from " + show(w["frozen_mw"], " MW")
    state = "Pending reassessment" if w["state"] == "pending" else "Active"
    note = ""
    if w["pending_since"]:
        reason = (
            ", ".join(REASONS.get(r, r) for r in w["reasons"]) or "Awaiting recovery confirmation"
        )
        note = f"<p>{escape(reason)} · Pending since {when(w['pending_since'])}"
        if "pending_minutes" in w:
            note += f" ({int(w['pending_minutes'])} min)"
        note += f"</p><p>Last valid assessment {when(w['last_valid_assessment_at'])}</p>"
    next_at = " · " + when(w["next_assessment_at"]) if w["next_assessment_at"] else ""
    return f"""<section><span class="state">{state}</span>
    <h3>{name}</h3><div>{value}</div><p>Duration {int(w["duration_minutes"])} min</p>
    {note}<p>Recovery {int(w["progress"])} of {int(w["required"])} · {rule}</p>
    <p>{escape(w["next_action"])}{next_at}</p></section>"""


def site_label(site, names):
    if site not in names:
        return escape(site)
    return f'{escape(names[site])} <small class="site-id">{escape(site)}</small>'


def card(row, names):
    x = row["calculation"]
    station = x.get("station", {})
    items = [
        ("Measurement end", when(x.get("slot_end"))),
        ("Assessed", when(x.get("assessed_at"))),
        (
            "Station",
            escape(str(station.get("name") or "—"))
            + " · "
            + escape(str(station.get("external_id") or "—")),
        ),
        ("Source", escape(str(station.get("provider") or "—"))),
        ("Observed", when(x.get("observed_at"))),
        ("Daylight", {True: "Yes", False: "No", None: "Unknown"}[x.get("daylight")]),
        (
            "Exact expected MW",
            escape(format(x["expected_mw"].normalize(), "f"))
            if x.get("expected_mw") is not None
            else "—",
        ),
        (
            "Shortfall before display rounding",
            escape(format((x["shortfall_fraction"] * 100).normalize(), "f")) + "%"
            if x.get("shortfall_fraction") is not None
            else "—",
        ),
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
    label = {
        1: "1 · Underperformance",
        2: "2 · Meter check",
        3: "3 · Pending",
        None: "No open warnings",
    }[row["group"]]
    exclusion = x.get("exclusion")
    message = (
        REASONS.get(exclusion, exclusion) if exclusion else difference(x.get("shortfall_fraction"))
    )
    if exclusion == "maintenance" and x.get("maintenance_active") is False:
        message = "Maintenance ended · This interval overlapped the outage"
    if row.get("historical"):
        message = "Historical · " + message
    expected = (
        "of " + show(x.get("expected_mw"), " MW") + " expected"
        if not exclusion
        else "· Assessment paused"
    )
    if x.get("uncapped_mw") is not None and x["uncapped_mw"] > x["rating_mw"]:
        flags += "<p>Capped at rated power</p>"
    status = row.get("interval_status", {})
    note = previous_reading(status.get("previous"))
    if note:
        flags += "<p>" + note + "</p>"
    return f"""<article id="site-{escape(row["site"])}" tabindex="-1" data-group="{row["group"]}"><header><h2>{site_label(row["site"], names)}</h2>
      <span>{label}</span></header>
      <p class="reading">{show(x.get("actual_mw"), " MW")} <small>{expected}</small></p>
      <p>{escape(message)} · {escape(status.get("status", ""))}</p>{flags}{reasons}
      <details><summary>How was this calculated?</summary>
      <p>Expected power = rated MW × radiation / 1,000 × factor, capped at rated power.</p>
      <dl>{dl}</dl><p>Evidence {escape(x.get("evidence", "")[:12])}</p></details></article>"""


def previous_reading(previous):
    if not previous:
        return ""
    if previous["end"] is None:
        return "No previous reading · —"
    at = previous["end"].astimezone(MADRID)
    return f"Outdated · {show(previous['mw'], ' MW')} at {at:%d %b %Y %H:%M %z}"


def view_attr(tech):
    return f'data-view="{tech}"' + ("" if tech == "all" else " hidden")


def coverage(overview, names, subsets):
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
        tech = SITES.get(row["site"], {}).get("tech", "")
        details.append(
            f'<li id="coverage-{name}" data-view="all {escape(tech)}" tabindex="-1"><b>{site_label(row["site"], names)}</b><span>{status}</span><b>{value}</b>'
            + (f"<small>{note}</small>" if note else "")
            + "</li>"
        )
    labels = previous = ""
    for tech, data in {"all": {"overview": overview}, **subsets}.items():
        report = data["overview"]
        labels += f"<span {view_attr(tech)}>{escape(report['status'])}</span>"
        last = previous_reading(report.get("previous"))
        if last:
            title = "portfolio" if tech == "all" else tech
            previous += f"<p {view_attr(tech)}>Last {title} total · {last}</p>"
    expanded = (
        " open" if label != "Complete" or any(r.get("pending_revision") for r in rows) else ""
    )
    return f"""<details class="coverage"{expanded}>
    <summary>Site coverage · {labels}</summary>{previous}
    <ul>{"".join(details)}</ul></details>"""


def technology_filter(label):
    return f"""<nav class="tech-filter" aria-label="{label}" hidden>
      <button value="all" aria-pressed="true">All</button>
      <button value="solar" aria-pressed="false">{icon("solar")} Solar</button>
      <button value="wind" aria-pressed="false">{icon("wind")} Wind</button>
    </nav>"""


def banner(tech, data, rows, wind):
    overview = data.get("overview", {})
    energy = data.get("energy", [])
    review = f"Plants to review<strong>{sum(bool(r['warnings']) for r in rows)}</strong>"
    if tech == "wind" or (wind and not rows):
        review = f"Wind farms<strong>{len(wind)}</strong>"
    partial = energy and energy[0]["status"] != "Complete"
    note = f" · {escape(energy[0]['status'])}" if partial else ""
    return f"""<section class="metrics" data-banner="{tech}" {view_attr(tech)}
        aria-label="{tech.capitalize()} totals">
    <div>Reported power<strong>{show(overview.get("mw"), " MW")}</strong></div>
    <div>Sites reporting<strong>{int(overview.get("reported", 0))} / {int(overview.get("expected", 0))}</strong></div>
    <div>Energy in fixture{note}<strong>{show(energy[0]["energy_mwh"], " MWh") if energy else "—"}</strong></div>
    <div>{review}</div></section>"""


def summaries(overview, names, rows, wind):
    states = {None: "No open warnings", 1: "Underperformance", 2: "Meter check", 3: "Pending"}
    by_site = {row["site"]: states[row["group"]] for row in rows}
    links = []
    for item in overview["sites"]:
        site = item["site"]
        tech = SITES[site]["tech"]
        dest = "site" if site in by_site or site in wind else "coverage"
        status = by_site.get(site, escape(item["status"]))
        if site in wind:
            report = wind[site][0]
            status = f"{int(report['totals']['Candidate'])} candidate starts"
            if report["run"]:
                status += " · Forecast " + escape(report["run"]["id"])
        links.append(f"""<a class="site-summary" href="#{dest}-{escape(site)}">
          {icon(tech)}<b>{site_label(site, names)}</b>
          <span>{status}</span><b>{show(item["mw"], " MW")}</b></a>""")
    return f"""<div class="summaries" data-view="all" hidden>
        <p>Wind windows are simulated. No work authorization.</p>
        <div>{"".join(links)}</div></div>"""


def snapshot(result):
    css = Path(__file__).with_name("overview.css").read_text()
    script = Path(__file__).with_name("overview.js").read_text() + "\nmount(document);"
    wind = result.get("wind", {})
    if wind:
        css += "\n" + Path(__file__).with_name("windows.css").read_text()
        script += (
            "\n" + Path(__file__).with_name("windows.js").read_text() + "\nmountWindows(document);"
        )
    script_digest = b64encode(sha256(script.encode()).digest()).decode()
    digest = b64encode(sha256(css.encode()).digest()).decode()
    overview = result.get("overview", {})
    subsets = result.get("subsets", {})
    rows = result["value"]
    scope = result.get("scope", [])
    names = nearby_places(scope, overview)
    assigned = ", ".join(f"{names[s]} ({s})" if s in names else s for s in scope)
    if len(scope) > 4:
        assigned = str(len(scope))
    assignment = f"<span {view_attr('all')}>Assigned sites · {escape(assigned)}</span>"
    for tech, data in subsets.items():
        count = int(data["overview"]["expected"])
        assignment += f"<span {view_attr(tech)}>{tech.title()} · {count} of {len(scope)} assigned sites</span>"
    content = "".join(card(r, names) for r in rows) or "<p>No open investigations.</p>"
    heading = "Portfolio overview" if wind else "Solar investigations"
    pins = rows + [{"site": site, "group": 4} for site in wind]
    planner = planning(wind, names) if wind else ""
    select_map = summary = ""
    banners = banner("all", result, rows, wind)
    if subsets:
        select_map = technology_filter("Map technology")
        summary = (
            '<div class="headline"><h2>Sites</h2>'
            + technology_filter("Site technology")
            + "</div>"
            + summaries(overview, names, rows, wind)
        )
        banners += "".join(banner(k, v, rows, wind) for k, v in subsets.items())
        planner = f'<div data-view="wind">{planner}</div>'
    if wind and rows:
        content_heading = '<h2 class="solar-heading">Solar investigations</h2>'
    else:
        content_heading = ""
    hidden = " hidden" if wind and not rows else ""
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'sha256-{digest}'; script-src 'sha256-{script_digest}'; connect-src 'none'; base-uri 'none'; form-action 'none'">
    <title>{heading} · Simulation</title><style>{css}</style>
    <main><div class="top">REI / Portfolio operations <span>Simulation · Offline snapshot</span></div>
    <div class="headline"><h1>{heading}</h1>{select_map}</div>
    <p>{assignment} · Europe/Madrid · <time>{when(overview.get("end"))}</time></p>
    {banners}
    {site_map(names, overview, pins, show)}
    {coverage(overview, names, subsets)}
    {summary}{planner}<div data-view="solar"{hidden}>{content_heading}
    <nav id="choose" aria-label="Filter investigations" hidden>
      <button value="all" aria-pressed="true">Show all</button>
      <button value="1">Underperformance</button><button value="2">Meter check</button>
      <button value="3">Pending</button><small id="shown" aria-live="polite"></small>
    </nav>
    <div class="cards">{content}</div></div>
    <footer>Simulated generation and weather fixtures · No equipment control · {escape(result.get("version", "")[:12])}</footer>
    </main><script type="module">{script}</script></html>"""
