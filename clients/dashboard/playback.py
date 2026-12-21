"""Self-contained synthetic dashboard. No remote scripts, fonts or embedded credentials."""

import base64
import hashlib
import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from services.calendar import MADRID

ROOT = Path(__file__).parent


def _encode(value):
    if isinstance(value, Decimal):
        return float(value)
    if isinstance(value, datetime) and value.utcoffset() is not None:
        return value.astimezone(MADRID).isoformat()
    raise TypeError("expected an offset timestamp or decimal")


def serialize(value):
    return json.dumps(value, default=_encode, allow_nan=False, separators=(",", ":")).replace(
        "<", "\\u003c"
    )


def _hash(source):
    return base64.b64encode(hashlib.sha256(source.encode()).digest()).decode()


def page(frames):
    if frames is not None and (not frames or any(row["site"] != "S01" for row in frames)):
        raise PermissionError
    style = (ROOT / "playback.css").read_text()
    script = (
        "const frames="
        + serialize(frames)
        + ";\n"
        + (ROOT / "refresh.js").read_text()
        + (ROOT / "solar.js").read_text()
    )
    connect = "'none'" if frames is not None else "'self'"
    policy = (
        f"default-src 'none'; script-src 'sha256-{_hash(script)}'; style-src 'sha256-{_hash(style)}'; "
        f"connect-src {connect}; form-action 'none'; base-uri 'none'"
    )
    return (
        (ROOT / "playback.html")
        .read_text()
        .replace("{{policy}}", policy)
        .replace("{{style}}", style)
        .replace("{{script}}", script)
    )
