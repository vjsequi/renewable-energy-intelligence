"""Deterministic Pub/Sub double. Archive entries model the data field after Avro decoding."""

from concurrent.futures import Future
from datetime import timedelta

import yaml

from services.config.sites import ROOT

CONTRACT = yaml.safe_load((ROOT / "ops/delivery.yaml").read_text())
PROJECT = "projects/rei-synthetic-test"
TOPIC = f"{PROJECT}/topics/rei-test-{CONTRACT['topics']['receipts']}"
WAREHOUSE = f"{PROJECT}/subscriptions/rei-test-{CONTRACT['subscriptions']['warehouse']}"


class FixtureBroker:
    def __init__(self, clock):
        self.clock = clock
        self.changes = []
        self.warehouse = []
        self.archive = []

    def publish(self, topic, data):
        if topic != TOPIC:
            raise ValueError("unexpected fixture topic")
        self.changes.append(data)
        message = str(len(self.changes))
        published = self.clock() + timedelta(milliseconds=500)
        self.warehouse.append((WAREHOUSE, message, published, data, "{}"))
        self.archive.append(data)
        acknowledged = Future()
        acknowledged.set_result(message)
        return acknowledged
