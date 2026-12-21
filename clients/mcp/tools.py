"""Isolated tool adapter. No dynamic command or database access."""


def call(reader, user, tool, *, sites=None, path="cache", **options):
    return reader.query(user, tool, sites=sites, path=path, **options)


def invoke(reader, authority, delegation, name, arguments):
    """Only named decision tools can be called with a trusted user delegation."""
    if not isinstance(arguments, dict) or "query" in arguments:
        raise PermissionError
    return authority.read(reader, delegation, "mcp", {"query": name} | arguments)
