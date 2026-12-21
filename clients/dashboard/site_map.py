"""Self-contained schematic of the northwest Spain pilot, using only scoped site IDs."""

from html import escape
from math import cos, radians
from pathlib import Path

from services.config.sites import SITES

# Regional map in longitude/latitude. At this scale a local equirectangular
# projection keeps the small separations between the pilot sites legible.
REGION = Path(__file__).with_name("northwest.svg").read_text()
LOCATOR = Path(__file__).with_name("spain.svg").read_text()
PLACES = (
    ("Vigo", 42.24, -8.72),
    ("Pontevedra", 42.43, -8.64),
    ("Ourense", 42.34, -7.86),
    ("Ponferrada", 42.55, -6.60),
    ("Astorga", 42.46, -6.05),
    ("Puebla de Sanabria", 42.05, -6.63),
    ("Verín", 41.94, -7.44),
    ("León", 42.60, -5.57),
    ("Lugo", 43.01, -7.56),
    ("Santiago de Compostela", 42.88, -8.54),
    ("A Coruña", 43.36, -8.41),
)


def site_map(scope, overview, cards, show):
    # The site registry supplies coordinates only. Never enumerate it for visibility.
    sites = {
        row["site"]: row
        for row in overview.get("sites", [])
        if row["site"] in scope and row["site"] in SITES
    }
    if not sites:
        return ""
    groups = {r["site"]: r["group"] for r in cards}
    # Keep a stable frame when opening either solar role. The six-site fixture
    # spans a longer north-south corridor and needs a wider field of view.
    mixed = any(SITES[s]["tech"] == "wind" for s in sites)
    lat, lon, scale, height = (42.5, -7.5, 226, 312) if mixed else (42.2, -7.2, 340, 270)
    dx = scale * cos(radians(lat))
    # Leave room to the east for the widest marker at narrow phone widths.
    cx, cy = (536 if mixed else 560) - lon * dx, height / 2 + lat * scale

    def position(latitude, longitude):
        return f"translate({cx + longitude * dx:.2f} {cy - latitude * scale:.2f})"

    places = "".join(
        f'<g transform="{position(y, x)}"><circle r="3"/><text x="7" y="4">{label}</text></g>'
        for label, y, x in PLACES
    )
    regions = "".join(
        f'<text transform="{position(y, x)}">{label}</text>'
        for label, y, x in [
            ("GALICIA", 42.52, -7.45),
            ("CASTILLA Y LEÓN", 42.24, -5.85),
            ("PORTUGAL", 41.86, -8.1),
        ]
    )
    pins = []
    for site, row in sites.items():
        dest = "site" if site in groups else "coverage"
        group = groups.get(site) or 0
        power = show(row["mw"], " MW")
        label = escape(site)
        pins.append(f"""<a class="marker" data-group="{group}" href="#{dest}-{label}"
            aria-label="{label}, {power}, view site details" transform="{position(*SITES[site]["location"])}">
          <rect x="-21" y="-22" width="171" height="44" fill="transparent"/>
          <circle r="16" class="halo"/><circle r="8" class="point"/>
          <rect x="14" y="-17" width="136" height="34" rx="8" class="tag"/>
          <text x="24" y="5">{label}</text><text x="58" y="5" class="pin-power">{power}</text>
          <path d="M135 -4 l4 4 -4 4" class="arrow"/>
        </a>""")

    return f"""<div class="site-map" role="group" aria-label="Site locations in northwest Spain">
      <svg class="region" width="1120" height="{height}" viewBox="0 0 1120 {height}"
          xmlns="http://www.w3.org/2000/svg" aria-label="Select a site for its details">
        <g aria-hidden="true" transform="translate({cx:.3f} {cy:.3f}) scale({dx:.5f} -{scale})">{REGION}</g>
        <g aria-hidden="true" class="places">{places}</g>
        <g aria-hidden="true" class="regions">{regions}</g>
        {"".join(pins)}
      </svg>
      {LOCATOR}
      <svg class="north" viewBox="0 0 26 44" aria-hidden="true">
        <text x="13" y="12" text-anchor="middle">N</text>
        <path d="M13 17 4 41 13 36 22 41Z" fill="#fff" stroke="currentColor"/>
        <path d="M13 17 4 41 13 36Z" fill="currentColor"/>
      </svg>
    </div>"""
