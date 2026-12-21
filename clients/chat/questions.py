"""Local typed-intent adapter. Conversation text never reaches the data layer."""


def ask(reader, user, intent, *, sites=None, path="cache", **options):
    return reader.query(user, intent, sites=sites, path=path, **options)
