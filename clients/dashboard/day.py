"""Portable day replay and loopback dashboard share the same scoped UI."""

from html import escape

from astral import Observer, SunDirection
from astral.sun import time_at_elevation

from clients.dashboard.playback import ROOT, _hash, serialize
from clients.dashboard.render import REASONS, show, site_label, technology_filter
from clients.dashboard.site_map import PLACES, icon, nearby_places, site_map
from services.calendar import MADRID
from services.config.sites import SITES


def replay_point(tech):
    if tech == "wind":
        symbol = """<svg aria-hidden="true" data-icon="turbine" width="22" height="22"
          viewBox="0 0 24 24" fill="currentColor">
          <path d="M11.5 10 10.6 23H13.4L12.5 10Z"/>
          <g class="rotor">
            <path d="M11.6 10 10.6 5 12 0 13 5 12.4 10Z"/>
            <path transform="rotate(120 12 10)" d="M11.6 10 10.6 5 12 0 13 5 12.4 10Z"/>
            <path transform="rotate(240 12 10)" d="M11.6 10 10.6 5 12 0 13 5 12.4 10Z"/>
            <circle cx="12" cy="10" r="1.7"/>
          </g></svg>"""
    else:
        symbol = icon(tech)
    return f'<span class="point">{symbol}</span>'


def layer_controls(technologies):
    controls = []
    if "wind" in technologies:
        controls.append(("motion", "Animate turbines"))
    if "solar" in technologies:
        controls.append(("events", "Timeline markers"))
    return "".join(
        f'<label><input id="layer-{name}" type="checkbox" checked>{label}</label>'
        for name, label in controls
    )


def panel(site, names):
    tech = SITES[site]["tech"]
    solar = tech == "solar"
    label = site_label(site, names)
    evidence = (
        '<p class="observation"></p><p class="diagnosis"></p>'
        if solar
        else "<p>Generation only. This replay does not assess wind inspection windows.</p>"
    )
    return f"""<details id="site-{escape(site)}" data-view="all {tech}" class="station">
      <summary>
        <span class="place">{icon(tech)}<span>{label}</span></span>
        <span class="condition"></span>
        <span class="power"></span><span class="energy"></span>
      </summary>
      <div class="detail">
        <header><b>{tech.capitalize()} · {SITES[site]["rating_mw"]} MW rated</b>
          <span class="asof"></span></header>
        <p class="output-summary"></p>
        <p class="local-context"></p>
        {evidence}
        <figure>
          <svg viewBox="0 0 576 100" preserveAspectRatio="none" aria-hidden="true">
            <path class="grid" d="M0 0H576M0 50H576M0 100H576M144 0V100M288 0V100M432 0V100"/>
            <path class="fill"/><path class="actual"/><path class="expected"/><path class="now"/>
          </svg>
          <div class="axis"><span>00</span><span>06</span><span>12</span><span>18</span><span>24</span></div>
          <figcaption>Reported MW{" · <span>Expected MW</span>" if solar else ""}
            <span class="peak"></span></figcaption>
        </figure>
      </div>
    </details>"""


def light_times(day):
    """Illustrative Madrid twilight. Plant eligibility still uses the individual site."""
    city = Observer(*PLACES["Madrid"])
    return [
        time_at_elevation(city, angle, day, direction, MADRID, with_refraction=False)
        for direction, angles in (
            (SunDirection.RISING, (-6, 0, 6)),
            (SunDirection.SETTING, (6, 0, -6)),
        )
        for angle in angles
    ]


def page(scope, frames, *, day):
    if (
        not scope
        or not set(scope) <= SITES.keys()
        or (
            frames is not None
            and (not frames or any(row["sites"].keys() != set(scope) for row in frames))
        )
    ):
        raise PermissionError
    overview = {"sites": [{"site": s, "mw": None, "status": "Waiting"} for s in scope]}
    names = nearby_places(scope, overview)
    metadata = {
        s: {"name": names[s], "tech": SITES[s]["tech"], "rating": SITES[s]["rating_mw"]}
        for s in scope
    }
    technologies = {v["tech"] for v in metadata.values()}
    mixed = len(technologies) > 1
    cards = [{"site": s, "group": 0} for s in scope]
    style = (ROOT / "overview.css").read_text() + (ROOT / "day.css").read_text()
    style += (ROOT / "layers.css").read_text()
    lighting = light_times(day)
    script = (
        (ROOT / "overview.js").read_text()
        + "\n"
        + (ROOT / "layers.js").read_text()
        + "\n"
        + (ROOT / "day.js").read_text()
        + f"\nmountDay(document,{serialize(metadata)},{serialize(REASONS)},"
        + f"{serialize(lighting)},{serialize(frames)});"
    )
    connect = "'none'" if frames is not None else "'self'"
    policy = (
        f"default-src 'none'; script-src 'sha256-{_hash(script)}'; style-src 'sha256-{_hash(style)}'; "
        f"connect-src {connect}; form-action 'none'; base-uri 'none'"
    )
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{policy}">
<title>Portfolio replay · Renewable Energy Intelligence</title><style>{style}</style></head>
<body><main>
<div class="brand"><b><svg width="30" height="30" viewBox="0 0 30 30" aria-hidden="true">
<rect width="30" height="30" rx="8" fill="#115746"/>
<path d="M5 18h5l4-9 4 13 3-8h4" fill="none" stroke="#c3efaa" stroke-width="2.4" stroke-linejoin="round"/>
</svg>Renewable Energy Intelligence</b><span>Simulation</span></div>
<p role="status" id="notice">Waiting for the first complete set of site reports…</p>
<noscript>Enable JavaScript to play this synthetic exercise.</noscript>
<div id="dashboard" hidden>
<header class="headline"><h1>Portfolio replay</h1>
{technology_filter("Map technology") if mixed else ""}</header>
<div class="player" id="player">
  <div class="clock"><time id="clock"></time><span>{day:%d %b %Y}<br>Madrid · {lighting[0]:%Z}</span></div>
  <div class="transport">
    <button id="play" type="button">Play</button>
    <button id="step" type="button" aria-label="Advance five minutes">+5 min</button>
    <select id="speed" aria-label="Playback speed">
      <option value="60">60×</option><option value="300" selected>300×</option>
      <option value="600">600×</option><option value="1500">1500×</option>
    </select>
    <button id="jump" type="button">Next event</button>
    <button id="follow" type="button" hidden>Catch up</button>
  </div>
  <div class="scrub">
    <input id="seek" type="range" min="0" max="287" step="1" value="0" aria-label="Madrid time">
    <div id="event-track" role="group" aria-label="Warning times" hidden></div>
    <div class="axis"><span>00</span><span>06</span><span>12</span><span>18</span><span>24</span></div>
    <div class="event-key"><span><i class="opened"></i>Opened</span>
      <span><i class="pending"></i>Pending</span><span><i class="cleared"></i>Cleared</span></div>
  </div>
</div>
<section class="metrics" aria-label="Selected portfolio">
<div>Reported power<strong id="total"></strong></div>
<div>Sites reporting<strong id="reporting"></strong></div>
<div><span id="energy-label">Day energy</span><strong id="energy"></strong></div>
<div><span id="review-label">Plants to review</span><strong id="review"></strong></div>
</section>
<div class="map-frame">
{site_map(names, overview, cards, show, point=replay_point)}
<div class="map-key">
  <span class="sky" title="Simulated light over Madrid">
    <svg viewBox="0 0 24 24" width="21" height="21" aria-hidden="true">
      <path class="moon" d="M20 15.1A9 9 0 0 1 8.9 4a8.6 8.6 0 1 0 11.1 11.1Z"/>
      <g class="sun"><circle cx="12" cy="12" r="5"/>
        <path d="M12 1v2m0 18v2M1 12h2m18 0h2M4.2 4.2l1.5 1.5m12.6 12.6 1.5 1.5M4.2 19.8l1.5-1.5m12.6-12.6 1.5-1.5"/></g>
      <path class="horizon" d="M2 17h20M6 21h12M6 17a6 6 0 0 1 12 0M12 4v3M4 8l2 2m12 0 2-2"/>
    </svg>
    <b id="phase"></b>
  </span>
  <span class="key-label">Output vs rated power</span>
  <div class="levels">
    <span data-output="zero"><i></i>Zero</span>
    <span data-output="low"><i></i>Low <small>&lt;30%</small></span>
    <span data-output="medium"><i></i>Medium <small>30–&lt;70%</small></span>
    <span data-output="high"><i></i>High <small>≥70%</small></span>
  </div>
</div>
<div class="layers" role="group" aria-label="Replay layers">
  {layer_controls(technologies)}
</div>
<template id="site-context">
  <span class="conditions">
    <span class="weather-badge">
      <svg class="weather-icon" viewBox="0 0 20 20" width="18" height="18" aria-hidden="true">
        <path class="vane" d="M10 1 17 18 10 14 3 18Z" fill="currentColor"/>
        <path class="cloud" d="M5 16a4 4 0 0 1-1-7.9A5.5 5.5 0 0 1 14.8 8a4 4 0 1 1 .2 8Z"
              stroke="currentColor" stroke-width="1.6" fill="none"/>
      </svg>
      <span class="weather-reading"></span>
    </span>
    <span class="trend-line">
      <span class="trend" aria-hidden="true">
        <svg viewBox="0 0 16 16" width="14" height="14" stroke="currentColor" fill="none"
          stroke-width="2.1" stroke-linejoin="round" stroke-linecap="round">
          <path d="M2 8H14M9 3l5 5-5 5"/></svg>
      </span>
      <span class="trend-reading"></span>
    </span>
  </span>
</template>
</div>
<div class="summary-line"><div id="message" role="status"></div><span id="coverage"></span></div>
<header class="headline"><h2>Site readings</h2>
{technology_filter("Readings technology") if mixed else ""}</header>
<div class="stations">{"".join(panel(s, names) for s in scope)}</div>
<section id="history"><h2>Solar warning history</h2>
<p id="empty">No warnings so far today.</p><ol></ol></section>
<footer><a href="#player">Back to replay controls ↑</a><br>Synthetic pilot · Five-minute averages ending at the time shown. Energy accumulates from midnight.
Map locations are approximate. No work is authorised by this exercise.</footer>
</div></main><script type="module">{script}</script></body></html>"""
