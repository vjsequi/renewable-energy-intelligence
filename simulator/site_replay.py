"""Private, accelerated replay of past weather through six loopback HTTPS senders."""

import argparse
import csv
import json
import math
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, wait
from contextlib import ExitStack, contextmanager, suppress
from datetime import timedelta
from decimal import Decimal
from hashlib import sha256
from io import StringIO
from pathlib import Path
from time import sleep

from astral import Observer
from astral.sun import elevation

from services.calendar import STEP, utc
from services.config.sites import ROOT, SITES
from services.intake.delivery import decode, reconcile
from services.intake.staging import Reading, winners
from simulator.gateways import tick
from simulator.site_receiver import receiver

HOUR = timedelta(hours=1)
# Three five-second attempts, two bounded retry delays and local scheduling margin.
FRAME_TIMEOUT = 30.0
EXAMPLE = ROOT / "tests/fixtures/synthetic_hours.csv"
FIELDS = ["hour_start_utc", "site", "ghi_w_m2", "wind_100m_m_s"]


def wind_fraction(v):
    if v < 3 or v >= 25:
        return 0
    return min(1.0, (v**3 - 3**3) / (12**3 - 3**3))


def drivers(site, hour, mean):
    """Shape hourly horizontal irradiance by daylight before applying the plant cap."""
    cfg = SITES[site]
    if cfg["tech"] == "wind":
        return [wind_fraction(mean)] * 60
    observer = Observer(*cfg["location"])
    weights = []
    for minute in range(60):
        at = hour + timedelta(minutes=minute, seconds=30)
        angle = elevation(observer, at, with_refraction=False)
        weights.append(max(0.0, math.sin(math.radians(angle))))
    total = sum(weights)
    if not total:
        return [0.0] * 60
    scale = mean * 60 * float(cfg["performance_factor"]) / (1000 * total)
    return [min(1.0, weight * scale) for weight in weights]


def archive(path, start):
    """Validate all rows before publishing anything. The source clock is always UTC."""
    with path.open("rb") as stream:
        raw = stream.read(1024 * 1024 + 1)
    if len(raw) > 1024 * 1024:
        raise ValueError("archive exceeds one MiB")
    rows = csv.reader(StringIO(raw.decode("utf-8")), strict=True)
    if next(rows, []) != FIELDS:
        raise ValueError("expected hourly GHI and 100 m wind in the documented units")
    by_hour = {}
    for timestamp, site, ghi, speed in rows:
        at = utc(timestamp)
        if not timestamp.endswith("Z") or at != at.replace(minute=0, second=0, microsecond=0):
            raise ValueError("expected UTC hour start")
        hour = by_hour.setdefault(at, {})
        if site not in SITES or site in hour:
            raise ValueError("unknown or duplicate site-hour")
        solar = SITES[site]["tech"] == "solar"
        if (solar and speed) or (not solar and ghi):
            raise ValueError("unexpected variable for this technology")
        value = float(ghi if solar else speed)
        if not math.isfinite(value) or value < 0:
            raise ValueError("invalid weather value")
        hour[site] = value
    if (
        not by_hour
        or len(by_hour) > 168
        or max(by_hour) - min(by_hour) != (len(by_hour) - 1) * HOUR
    ):
        raise ValueError("expected one to 168 consecutive hours")
    first = min(by_hour)
    if first.replace(year=start.year) != start:
        raise ValueError("match the source month, day and UTC hour")
    for cfg in SITES.values():
        if start < utc(cfg["since"]) or (
            cfg["until"] and start + len(by_hour) * HOUR > utc(cfg["until"])
        ):
            raise ValueError("replay outside active site dates")
    return sha256(raw).hexdigest(), by_hour


def slots(path, start, folder, *, seed):
    start = utc(start)
    yield from frames(archive(path, start), start, folder, seed=seed)


def frames(history, start, folder, *, seed, faults_at=None):
    previous = {}
    digest, hours = history
    for offset, source in enumerate(sorted(hours)):
        hour = start + offset * HOUR
        values = {s: drivers(s, hour, v) for s, v in hours[source].items()}
        ref = f"hourly-v1/{digest}/{source.isoformat()}"
        for i in range(0, 60, 5):
            end = hour + timedelta(minutes=i + 5)
            inputs = {
                site: (ref, values[site][i : i + 5])
                if site in values
                else (ref + "/independent", None)
                for site in SITES
            }
            reports = tick(
                folder,
                end,
                seed,
                drivers=inputs,
                faults=faults_at(end) if faults_at else None,
                previous=previous,
            )
            previous = {r["payload"]["site"]: r["payload"]["power_mw"] for r in reports}
            yield end, reports


@contextmanager
def sender():
    """Keep signing materials and the other senders' credentials out of the child."""
    process = subprocess.Popen(
        [sys.executable, "-I", "-S", str(Path(__file__).with_name("site_sender.py"))],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        env={},
    )
    try:
        yield process
    finally:
        try:
            with suppress(BrokenPipeError):
                process.stdin.close()
        finally:
            process.stdout.close()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def exchange(process, message):
    process.stdin.write(message)
    process.stdin.flush()
    reply = process.stdout.readline(2)
    if not reply:
        raise ConnectionError("sender exited without acknowledgement")
    if reply not in ("1\n", "2\n", "3\n"):
        raise ConnectionError("invalid acknowledgement from sender")
    return int(reply)


def send_frame(pool, senders, messages, deadline):
    """Bound all six writes, flushes and replies together, including the first handshake."""
    try:
        replies = [pool.submit(exchange, senders[s], message) for s, message in messages.items()]
        _, pending = wait(replies, timeout=max(0, deadline - time.monotonic()))
        if pending or time.monotonic() > deadline:
            raise TimeoutError("sender frame deadline exceeded")
    except BaseException:
        # Killing the pipe peers releases blocked I/O before executor shutdown joins workers.
        for process in senders.values():
            process.kill()
        raise
    return sum(reply.result() for reply in replies)


def summarize(lab, expected, attempts):
    broker = lab.broker
    confirmed = [row["attempt"] for row in lab.audit if row.get("decision") == "allow"]
    evidence = reconcile(
        broker.changes, [row[3] for row in broker.warehouse], broker.archive, confirmed=confirmed
    )
    if not evidence.complete or len(confirmed) != attempts:
        raise ValueError("unreconciled deliveries")
    readings = []
    for message in broker.changes:
        receipt = decode(message)
        event = json.loads(receipt.body, parse_float=Decimal)
        payload = event["payload"]
        readings.append(
            Reading(
                receipt.producer,
                utc(payload["end"]),
                receipt.submission,
                receipt.at,
                event["schema"],
                Decimal(payload["power_mw"]),
            )
        )
    result = winners(readings)
    if result.delayed or result.rejections or result.values.keys() != expected:
        raise ValueError("incomplete or disputed replay")
    energy = {
        s: float(sum(r.mw for r in result.values.values() if r.site == s) / 12) for s in SITES
    }
    return {
        "simulation": True,
        "reports": len(result.values),
        "attempts": attempts,
        "retries": result.duplicates,
        "energy_mwh": energy,
    }


def run(
    path, start, folder, *, speed=0, lose_first_ack=False, seed=71, faults_at=None, on_batch=None
):
    if not math.isfinite(speed) or (speed != 0 and speed < 1):
        raise ValueError("speed must be zero for immediate replay or at least one")
    start = utc(start)
    history = archive(path, start)
    digest, hours = history
    folder.mkdir(mode=0o700)
    truth = folder / "private"
    truth.mkdir(mode=0o700)
    schedule = frames(history, start, truth, seed=seed, faults_at=faults_at)
    end, sent_at = start, time.monotonic()
    expected = set()
    attempts = 0

    # The receiver stamps each attempt on its own lab clock. Authentication and
    # certificate lifetimes always follow the real clock, even during fast replay.
    def clock():
        return end + timedelta(seconds=time.monotonic() - sent_at)

    with receiver(clock, lose_first_ack=lose_first_ack) as lab, ExitStack() as stack:
        stream = stack.enter_context((folder / "receipts.jsonl").open("xb"))
        senders = {site: stack.enter_context(sender()) for site in SITES}
        pool = stack.enter_context(ThreadPoolExecutor(max_workers=len(senders)))
        began = time.monotonic()
        for index, (end, batch) in enumerate(schedule):
            if speed:
                sleep(max(0, began + index * STEP.total_seconds() / speed - time.monotonic()))
            sent_at = time.monotonic()
            previous = len(lab.broker.changes)
            by_site = {report["payload"]["site"]: report for report in batch}
            if len(batch) != len(senders) or by_site.keys() != senders.keys():
                raise ValueError("incomplete or duplicate sender frame")
            messages = {}
            for site, report in by_site.items():
                expected.add((site, end))
                header = json.dumps([lab.port, lab.certificate, site]) + "\n" if index == 0 else ""
                messages[site] = header + json.dumps([lab.token(site), report]) + "\n"
            attempts += send_frame(pool, senders, messages, sent_at + FRAME_TIMEOUT)
            received = lab.broker.changes[previous:]
            for message in received:
                stream.write(message + b"\n")
            stream.flush()
            if on_batch is not None:
                on_batch(end, received)
        result = summarize(lab, expected, attempts)
        result["input"] = (
            "synthetic example"
            if digest == sha256(EXAMPLE.read_bytes()).hexdigest()
            else "local file (unverified)"
        )
        result["fallback_site_hours"] = sum(len(SITES) - len(h) for h in hours.values())
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", type=Path, default=EXAMPLE)
    parser.add_argument("--start", type=utc, default="2026-06-18T10:00:00Z")
    parser.add_argument("--output", type=Path, required=True, help="new private directory")
    parser.add_argument(
        "--speed",
        type=float,
        default=0,
        help="0 immediate, 1 real time, 60 five seconds per interval",
    )
    parser.add_argument("--lose-first-ack", action="store_true")
    args = parser.parse_args()
    result = run(
        args.history, args.start, args.output, speed=args.speed, lose_first_ack=args.lose_first_ack
    )
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
