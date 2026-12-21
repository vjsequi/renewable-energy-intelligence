import json
from hashlib import sha256


def version(key, body):
    return sha256(
        json.dumps([key, body], sort_keys=True, default=str, allow_nan=False).encode()
    ).hexdigest()
