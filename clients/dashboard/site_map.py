"""Offline pilot geography. Only the overview and grants select visible sites."""

import csv
from html import escape
from math import asin, cos, radians, sin, sqrt
from pathlib import Path

from services.config.sites import SITES

HERE = Path(__file__).parent
REGION = (HERE / "northwest.svg").read_text()
PENINSULA = (HERE / "spain.svg").read_text()
with (HERE / "places.csv").open(encoding="utf-8") as source:
    PLACES = {
        r["place"]: (float(r["latitude"]), float(r["longitude"])) for r in csv.DictReader(source)
    }

# Only show general orientation labels on the basemap. The smaller landmarks
# used to name individual plants stay out of unrelated users' snapshots.
CITIES = (
    "Vigo",
    "Pontevedra",
    "Ourense",
    "Ponferrada",
    "Astorga",
    "Puebla de Sanabria",
    "Verín",
    "León",
    "Lugo",
    "Santiago de Compostela",
    "A Coruña",
    "Madrid",
    "Barcelona",
    "Sevilla",
    "Bilbao",
    "Valencia",
    "Zaragoza",
    "Valladolid",
    "Badajoz",
    "Granada",
    "Murcia",
    "Alicante",
    "Salamanca",
    "Toledo",
)


def distance_km(point, reference):
    lat, lon = map(radians, point)
    y, x = map(radians, reference)
    h = sin((lat - y) / 2) ** 2 + cos(lat) * cos(y) * sin((lon - x) / 2) ** 2
    return 12742 * asin(sqrt(min(h, 1)))


def nearby_places(scope, overview):
    """Match registered mainland coordinates to the closest listed landmark."""
    names = {}
    for row in overview.get("sites", []):
        site = row["site"]
        if site not in scope or site not in SITES:
            continue
        coords = SITES[site].get("location")
        if not isinstance(coords, (list, tuple)) or len(coords) != 2:
            continue
        lat, lon = coords
        if not all(type(v) in (float, int) for v in coords) or not (
            35 <= lat <= 44 and -10 <= lon <= 4
        ):
            continue
        names[site] = min(PLACES, key=lambda place: distance_km(coords, PLACES[place]))
    return names


def position(coords):
    return f'data-lat="{coords[0]}" data-lon="{coords[1]}"'


def icon(tech):
    if tech == "solar":
        paths = """<circle cx="12" cy="12" r="4.6" fill="currentColor" stroke="none"/>
        <path d="M12 1v3m0 16v3M1 12h3m16 0h3M4.2 4.2l2.2 2.2m11.2 11.2 2.2 2.2
        M4.2 19.8l2.2-2.2M17.6 6.4l2.2-2.2"/>"""
        symbol = "sun"
    else:
        paths = """<path d="M12 10 11 5l1-4 1 4-1 5 5.2 1.8 3.6 3.3-5-1.2L12 10
        8.2 14l-5 1.1 3.6-3.3Z M12 11l-1 12h2Z" fill="currentColor" stroke-width=".8"/>
        <circle cx="12" cy="10" r="1.9" fill="currentColor" stroke="none"/>"""
        symbol = "turbine"
    return f"""<svg aria-hidden="true" data-icon="{symbol}" width="22" height="22"
        viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"
        stroke-linecap="round" stroke-linejoin="round">{paths}</svg>"""


def marker_point(tech):
    return f'<span class="point">{icon(tech)}</span>'


def site_map(names, overview, cards, show, *, point=marker_point):
    if not names:
        return ""
    groups = {r["site"]: r["group"] for r in cards}
    places = "".join(
        f'<g {position(PLACES[name])}><circle r="3"/><text x="7" y="4">{escape(name)}</text></g>'
        for name in CITIES
    )
    pins = []
    for row in overview["sites"]:
        site = row["site"]
        if site not in names:
            continue
        dest = "site" if site in groups else "coverage"
        group = groups.get(site) or 0
        cfg = SITES[site]
        power = show(row["mw"], " MW")
        label = escape(site)
        place = escape(names[site])
        tech = escape(cfg["tech"].capitalize())
        rating = show(cfg["rating_mw"], " MW")
        status = escape(row["status"])
        detail = (
            f"{tech} · {power} reported · {rating} rated"
            if row["mw"] is not None
            else f"{tech} · {status} · {rating} rated"
        )
        km = distance_km(cfg["location"], PLACES[names[site]])
        pins.append(f"""<a class="marker" data-group="{group}" href="#{dest}-{label}"
            {position(cfg["location"])} data-distance="{km:.1f}" data-tech="{escape(cfg["tech"])}"
            aria-label="{place} · {label}, {detail}, view site details">
          {point(cfg["tech"])}<span class="tag"><b>{place}</b><small>{label}</small></span>
          <span class="pin-reading">{detail}</span></a>""")

    return f"""<div class="site-map" role="group" aria-label="Site locations in Spain">
      <svg class="region" aria-hidden="true" xmlns="http://www.w3.org/2000/svg">
        <defs>{PENINSULA}</defs>
        <g class="terrain"><use href="#peninsula"/>{REGION}</g>
        <g class="places">{places}</g>
        <g class="regions">
          <text data-lat="40.4" data-lon="-8.05">PORTUGAL</text>
          <text data-lat="40.85" data-lon="-4.2">SPAIN</text>
        </g>
      </svg>
      <svg class="locator" viewBox="0 0 180 144" role="img" aria-label="Site area in Spain">
        <use href="#peninsula" transform="translate(123 710) scale(12 -16)"/>
        <text x="84" y="71" text-anchor="middle" fill="#143f35" font-size="17" font-weight="700" letter-spacing="2">SPAIN</text>
        <rect class="extent" rx="4"/>
      </svg>
      <svg class="north" viewBox="0 0 26 44" aria-hidden="true">
        <text x="13" y="12" text-anchor="middle">N</text>
        <path d="M13 17 4 41 13 36 22 41Z" fill="#fff" stroke="currentColor"/>
        <path d="M13 17 4 41 13 36Z" fill="currentColor"/>
      </svg>
      <div class="pins">{"".join(pins)}</div>
      <div class="map-popover" id="site-tip" role="tooltip" hidden>
        <b></b><span></span><small></small>
      </div>
      <div class="map-list" id="nearby-sites" role="group" aria-label="Nearby sites" hidden>
        <header><b>Nearby sites</b><button type="button" aria-label="Close site list">×</button></header>
      </div>
    </div>"""
