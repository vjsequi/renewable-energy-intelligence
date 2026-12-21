"""Offline C23 workload. Run as python -m tests.load.portfolio in its own process."""

import json
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal
from math import ceil
from threading import Event, Lock
from time import perf_counter, process_time, time
from unittest.mock import patch

import jwt
from cryptography.hazmat.primitives.asymmetric import rsa

from clients.chat.questions import ask
from clients.mcp.tools import call
from services.calendar import STEP, utc
from services.config.sites import SITES
from services.intake.accept import Intake
from services.intake.identity import Bindings, token_verifier
from services.intake.staging import Reading, winners
from services.read.grants import Grants, Session
from services.read.query import Reader
from services.read.requests import Admission, dispatch
from services.summary.publish import Cache

ACTION = "generation_overview"
CHANNELS = ("dashboard", "chat", "mcp")


def assess(channel, durations, visibility):
    if not durations or not visibility:
        raise ValueError("incomplete measurements")
    p95 = sorted(durations)[ceil(0.95 * len(durations)) - 1]
    misses = sum(v > 60 for v in visibility)
    return {
        "reads": len(durations),
        "reports": len(visibility),
        "p95_ms": round(1000 * p95, 3),
        "worst_visibility_ms": round(1000 * max(visibility), 3),
        "misses": misses,
        "pass": misses == 0 and p95 <= (10 if channel == "chat" else 3),
    }


def credentials(sites):
    # Test-only identity issuer. No private material leaves this process.
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    now = int(time())
    claims = {"iat": now, "exp": now + 3600, "iss": "offline", "aud": "trial"}
    return token_verifier(key.public_key(), "offline", "trial", "test"), {
        s: jwt.encode(claims | {"sub": s}, key, algorithm="RS256") for s in sites
    }


def trial(path, size, viewers, periods=12):
    if size == 6:
        roster = dict(SITES)
    elif size == 500:
        roster = {f"Q{i:03}": dict(SITES["S01" if i % 2 else "W01"]) for i in range(size)}
    else:
        raise ValueError("unsupported pilot")
    with patch.dict(SITES, roster, clear=True):
        return run(path, tuple(roster), viewers, periods)


def run(path, sites, viewers, periods):
    count = Counter()
    metrics = Lock()
    durations = defaultdict(list)
    visibility = defaultdict(dict)
    start = now = utc("2026-06-18T09:00Z")

    def clock():
        return now

    def audit(row):
        with metrics:
            count["evidence_bytes"] += len(json.dumps(row, default=str).encode())
            count["denied" if row.get("decision") == "denied" else "allow"] += 1

    verify, tokens = credentials(sites)
    bindings = Bindings("test", {s: (s, "generation") for s in sites})
    queue = []

    def publish(receipt):
        queue.append(receipt)
        return receipt.id

    intake = Intake(clock, verify, bindings, publish, audit)
    grants = Grants(clock)
    users = [Session(f"viewer-{n}", True, start + timedelta(hours=2)) for n in range(viewers)]
    width = min(10, len(sites))
    scopes = [sites] + [(sites + sites)[i : i + width] for i in range(len(sites))]

    def assign(shared):
        for i, user in enumerate(users):
            grants.replace(user.subject, {ACTION: scopes[1 if shared else i % len(scopes)]})

    assign(False)
    ledger = defaultdict(list)
    snapshot = {}
    expected = {}
    received = {}
    epoch = 0

    def select(_, scope, filters):
        with metrics:
            count["builds"] += 1
            count["scan_budget_bytes"] += 4096 * len(scope)
        end = filters["end"]
        rows = []
        for s in scope:
            row = snapshot.get((s, end))
            rows.append(
                {
                    "site": s,
                    "submission": row.submission if row else None,
                    "mw": int(row.mw) if row else None,
                }
            )
        return {
            "sites": rows,
            "expected": len(scope),
            "reported": sum(r["mw"] is not None for r in rows),
            "mw": sum(r["mw"] or 0 for r in rows),
        }

    reader = Reader(grants, select, Cache(), audit, lambda scope: epoch, admission=Admission())

    def read(channel, user, end, **options):
        request = {"end": end.isoformat(), "page_size": 50, **options}
        before = perf_counter()
        if channel == "dashboard":
            result = dispatch(reader, user, {"query": ACTION, **request}, path=path)
        else:
            result = (ask if channel == "chat" else call)(
                reader, user, ACTION, path=path, **request
            )
        elapsed = perf_counter() - before
        with metrics:
            durations[channel].append(elapsed)
            count["response_bytes"] += len(json.dumps(result, default=str).encode())
        return result

    def check(user, scope, end, channel):
        token = None
        seen = {}
        wanted = {s: expected.get((s, end)) for s in scope}
        while True:
            result = read(channel, user, end, page_token=token)
            finished = perf_counter()
            value = result["value"]
            assert value["expected"] == len(scope)
            assert value["reported"] == sum(r is not None for r in wanted.values())
            assert value["mw"] == sum(r[1] for r in wanted.values() if r)
            for row in value["sites"]:
                sid = row["submission"]
                assert row["site"] not in seen
                seen[row["site"]] = (sid, row["mw"]) if sid else None
                if sid:
                    visibility[channel].setdefault(sid, finished - received[sid])
            token = result["next_page"]
            if not token:
                break
        assert seen == wanted
        return value["reported"]

    def reconnect():
        # Include queue time from simultaneous release through the last response.
        ready = Event()

        def request(user):
            ready.wait()
            result = read("dashboard", user, end)
            assert result["value"]["reported"] == width
            assert {r["site"] for r in result["value"]["sites"]} == set(scopes[1])
            return perf_counter()

        with ThreadPoolExecutor(max_workers=12) as pool:
            try:
                pending = [pool.submit(request, user) for user in users]
                released = perf_counter()
            finally:
                ready.set()
            elapsed = sorted(f.result() - released for f in pending)
        return elapsed[ceil(0.95 * len(users)) - 1]

    def send(batch, end, power):
        nonlocal epoch
        for site in batch:
            sid = f"r{len(received)}"
            raw = json.dumps(
                {
                    "kind": "generation",
                    "schema": 1,
                    "submission": sid,
                    "payload": {
                        "site": site,
                        "scenario": "trial",
                        "end": end.isoformat(),
                        "power_mw": power,
                    },
                }
            ).encode()
            received[sid] = perf_counter()
            status, _ = intake.accept(tokens[site], raw)
            assert status == 202
            expected[site, end] = sid, power
            count["intake_bytes"] += len(raw)
        count["peak_queue"] = max(count["peak_queue"], len(queue))
        for receipt in queue:
            payload = json.loads(receipt.body)["payload"]
            ledger[end].append(
                Reading(
                    receipt.producer,
                    utc(payload["end"]),
                    receipt.submission,
                    receipt.at,
                    receipt.schema,
                    Decimal(payload["power_mw"]),
                )
            )
        queue.clear()
        group = winners(ledger[end])
        assert not group.rejections and not group.delayed
        snapshot.update(group.values)
        epoch += 1

    wall, cpu = perf_counter(), process_time()
    coverage = []
    bursts = []
    for period in range(periods):
        now = end = start + STEP * period
        late = period == 0 and len(sites) == 500
        ends = [end]
        if period == 0 and len(sites) == 6:
            ends.extend(end - STEP * i for i in range(1, 10))
            for slot in ends[1:]:
                # Historical seed rows are superseded by nine prior-period corrections per site.
                for site in sites:
                    ledger[slot].append(
                        Reading(site, slot, f"seed-{site}-{slot}", slot, 1, Decimal(0))
                    )
        first = perf_counter()
        for slot in ends:
            send(sites[1:] if late else sites, slot, 1 + period % 5)
        bursts.append(perf_counter() - first)
        if not late:
            for slot in ends:
                for channel in CHANNELS:
                    check(users[0], sites, slot, channel)
        if late:
            for step in (0, 1):
                if step:
                    now += timedelta(seconds=1)
                    send(sites[:1], end, 1)
                coverage.append([check(users[i], scopes[i], end, "dashboard") for i in (0, 1, 11)])
                for channel in CHANNELS[1:]:
                    check(users[0], sites, end, channel)
            assert coverage == [[499, 9, 10], [500, 10, 10]]
        if period == 1:
            now += timedelta(seconds=1)
            send(sites[:1], start, 6)
            assert len(ledger[start]) == len(sites) + 1
            for channel in CHANNELS:
                check(users[0], sites, start, channel)
        if period == 0:
            assign(True)
            reader.cache = Cache()
            reconnect_p95 = reconnect()
            assign(False)
        for tick in range(20):
            for i, user in enumerate(users):
                now = end + timedelta(seconds=1 + 15 * tick + 14 * i / viewers)
                scope = scopes[i % len(scopes)]
                check(user, scope, end, "dashboard")
                if i == 1:
                    for channel in CHANNELS[1:]:
                        check(user, scope, end, channel)
    revoke = perf_counter()
    grants.replace(users[0].subject, {})
    try:
        read("dashboard", users[0], end)
    except PermissionError:
        count["revoke_us"] = round(1e6 * (perf_counter() - revoke))
    else:
        raise AssertionError("grant still usable")
    assert not queue and count["allow"] == len(received) + sum(map(len, durations.values()))
    assert all(visibility[c].keys() == received.keys() for c in CHANNELS)
    channels = {c: assess(c, durations[c], list(visibility[c].values())) for c in CHANNELS}
    count["reused"] = sum(map(len, durations.values())) - count["builds"]
    return {
        "route": path,
        "sites": len(sites),
        "viewers": viewers,
        "virtual_minutes": periods * 5,
        "reports": len(received),
        "coverage": coverage,
        "channels": channels,
        "counters": dict(count),
        "reconnect_p95_ms": round(1000 * reconnect_p95, 3),
        "max_burst_ms": round(max(bursts) * 1000, 3),
        "cpu_s": round(process_time() - cpu, 2),
        "wall_s": round(perf_counter() - wall, 2),
        "pass": reconnect_p95 <= 3
        and max(bursts) <= (5 if len(sites) == 500 else 60)
        and all(c["pass"] for c in channels.values()),
    }


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("run with assertions enabled")
    passed = True
    for size, viewers in [(6, 10), (500, 500), (500, 550)]:
        for route in ("direct", "cache"):
            report = trial(route, size, viewers)
            print(json.dumps(report), flush=True)
            passed &= report["pass"]
    raise SystemExit(0 if passed else 1)
