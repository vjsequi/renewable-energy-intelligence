"""Local typed-intent adapter. Conversation text never reaches the data layer."""

import re


def ask(reader, user, intent, *, sites=None, path="cache", **options):
    return reader.query(user, intent, sites=sites, path=path, **options)


def question(reader, authority, delegation, text):
    """Match only supported phrases. Never forward the original message or log it."""
    if not isinstance(text, str) or len(text) > 120:
        raise PermissionError
    phrase = " ".join(text.lower().split())
    if phrase in ("generation", "power", "energy", "status"):
        return {"clarify": "Do you mean current generation, energy today or solar investigations?"}
    wind = re.fullmatch(r"wind windows ([a-z0-9_-]{1,32})", phrase)
    if wind:
        return authority.read(
            reader, delegation, "chat", {"query": "wind_windows", "sites": [wind[1].upper()]}
        )
    if phrase == "latest forecast":
        return authority.read(
            reader, delegation, "chat", {"query": "portfolio_outlook", "kind": "latest"}
        )
    action = {
        "tomorrow forecast": "portfolio_outlook",
        "forecast accuracy": "forecast_accuracy",
        "current generation": "generation_overview",
        "energy today": "generation_energy",
        "wind windows": "wind_windows",
        "solar investigations": "solar_investigations",
    }.get(phrase)
    if not action:
        raise PermissionError
    return authority.read(reader, delegation, "chat", {"query": action})
