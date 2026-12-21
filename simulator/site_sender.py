"""One private pipe per virtual site. Only HTTPS to the in-process lab is supported."""

import json
import ssl
import sys
import time
from functools import partial
from http.client import HTTPException, HTTPSConnection


def post(port, context, token, body):
    connection = HTTPSConnection("127.0.0.1", port, context=context, timeout=5)
    try:
        connection.request(
            "POST",
            "/v1/submissions",
            body,
            {"Authorization": "Bearer " + token, "Content-Type": "application/json"},
        )
        response = connection.getresponse()
        data = response.read(4096)
        return (
            response.status,
            json.loads(data) if response.status == 202 else {},
            response.getheader("Retry-After"),
        )
    finally:
        connection.close()


def deliver(send, body, *, sleep=time.sleep):
    """Retry ambiguous handoffs with identical bytes. Never follow a redirect."""
    submission = json.loads(body)["submission"]
    for attempt in range(1, 4):
        try:
            status, ack, wait = send(body)
        except ssl.SSLError:
            raise
        except (OSError, HTTPException):
            status, wait = 503, None
        if status == 202:
            if (
                not isinstance(ack, dict)
                or ack.get("submission") != submission
                or not ack.get("publication")
                or not ack.get("attempt")
            ):
                raise ValueError("unmatched handoff")
            return attempt
        if status not in (429, 500, 502, 503, 504):
            raise ValueError("submission refused")
        if attempt < 3:
            delay = 0.25 * 2 ** (attempt - 1)
            if wait is not None:
                if not wait.isascii() or not wait.isdigit() or int(wait) > 5:
                    raise ValueError("retry outside lab budget")
                delay = max(delay, int(wait))
            sleep(delay)
    raise ConnectionError("handoff unconfirmed")


def main():
    port, cert, site = json.loads(sys.stdin.readline())
    context = ssl.create_default_context(cadata=cert)
    for line in sys.stdin:
        token, report = json.loads(line)
        if report["payload"]["site"] != site:
            raise ValueError("wrong site for sender")
        body = json.dumps(report, allow_nan=False, separators=(",", ":")).encode()
        attempts = deliver(partial(post, port, context, token), body)
        print(attempts, flush=True)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, HTTPException):
        sys.exit("Site handoff failed")
