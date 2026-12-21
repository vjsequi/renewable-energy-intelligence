"""Portable snapshot of authorized outlook and accuracy responses."""

from clients.dashboard.playback import ROOT, _hash, serialize


def page(data):
    style = (ROOT / "outlook.css").read_text()
    script = (ROOT / "outlook.js").read_text() + "\nmountOutlook(" + serialize(data) + ");"
    policy = (
        f"default-src 'none'; script-src 'sha256-{_hash(script)}'; style-src 'sha256-{_hash(style)}'; "
        "connect-src 'none'; form-action 'none'; base-uri 'none'"
    )
    return (
        (ROOT / "outlook.html")
        .read_text()
        .replace("{{policy}}", policy)
        .replace("{{style}}", style)
        .replace("{{script}}", script)
    )
