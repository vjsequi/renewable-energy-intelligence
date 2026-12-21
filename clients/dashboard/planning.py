"""Compact two scoped comparisons for offline replay. Keep the service decisions."""

import json
from decimal import Decimal
from html import escape

from services.read.windows import NOTICE


def encode(value):
    if isinstance(value, Decimal):
        return format(value.normalize(), "f")
    return value.isoformat()


def compact(report):
    # Overlapping windows share immutable measurement evidence, keyed by instant
    # including offset so the two autumn 02:00 readings cannot overwrite each other.
    hours = {}
    windows = []
    for row in report["windows"]:
        keys = []
        for c in row["checks"]:
            key = c["hour"].isoformat()
            if key not in keys:
                keys.append(key)
            hours.setdefault(key, {})[c["variable"]] = [
                c["reading"],
                c["margin"],
                c["reason"],
                c["breached"],
            ]
        windows.append(
            {
                k: row[k]
                for k in (
                    "start",
                    "end",
                    "rank",
                    "status",
                    "peak_gust",
                    "margins",
                    "partial",
                    "changed_hours",
                    "status_changed",
                    "new_start",
                    "current",
                    "elapsed",
                )
            }
            | {"hours": keys}
        )
    return report | {"hours": hours, "windows": windows}


def planning(reports, names):
    data = {s: [compact(a), compact(b)] for s, (a, b) in reports.items()}
    encoded = json.dumps(data, default=encode, allow_nan=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )
    options = "".join(
        f'<option value="{escape(s)}">{escape(names.get(s, s))} · {escape(s)}</option>'
        for s in reports
    )
    anchors = "".join(
        f'<span class="wind-anchor" id="site-{escape(s)}" tabindex="-1" aria-label="{escape(names.get(s, s))} wind planning"></span>'
        for s in reports
    )
    return f"""<section class="wind" aria-labelledby="wind-heading">
      {anchors}
      <header><h2 id="wind-heading">Wind maintenance</h2>
      <select aria-label="Wind site" id="wind-site">{options}</select></header>
      <div class="wind-body">
        <header class="wind-title"><div><b>Ground inspection</b> · 3 hours
          <p>48-hour forecast · Europe/Madrid</p></div>
          <span class="wind-notice">{NOTICE}</span></header>
        <div class="wind-revision"><div><b id="wind-version"></b>
          <p id="wind-issued"></p></div><button id="wind-refresh" type="button"></button></div>
        <p id="wind-update" role="status"></p>
        <div class="wind-key" id="wind-key" aria-label="Window status totals"></div>
        <p class="wind-help">Select a start to inspect three hours. Candidates rank by lowest peak gust, then earliest start.</p>
        <div id="wind-track"></div>
        <div id="wind-decision">
          <label for="wind-rank">Compare windows</label>
          <select id="wind-rank"></select>
          <div id="wind-detail" aria-live="polite"></div>
        </div>
        <details id="wind-forecast"><summary>Full hourly forecast</summary><div></div></details>
      </div>
      <script id="wind-data" type="application/json">{encoded}</script>
    </section>"""
