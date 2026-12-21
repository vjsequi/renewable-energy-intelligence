"""Local typed-intent adapter. Conversation text never reaches the data layer."""


def ask(reader, user, intent, *, sites=None, path="cache", **options):
    return reader.query(user, intent, sites=sites, path=path, **options)


def question(reader, authority, delegation, text):
    """Match only supported phrases. Never forward the original message or log it."""
    if not isinstance(text, str) or len(text) > 120:
        raise PermissionError
    phrase = " ".join(text.lower().split())
    if phrase in ("generation", "power", "energy", "status"):
        return {"clarify": "Do you mean current generation, energy today or solar investigations?"}
    action = {
        "current generation": "generation_overview",
        "energy today": "generation_energy",
        "solar investigations": "solar_investigations",
    }.get(phrase)
    if not action:
        raise PermissionError
    return authority.read(reader, delegation, "chat", {"query": action})
