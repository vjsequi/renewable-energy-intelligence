"""Isolated tool adapter. No dynamic command or database access."""


def call(reader, user, tool, *, sites=None, path="cache"):
    return reader.query(user, tool, sites=sites, path=path)
