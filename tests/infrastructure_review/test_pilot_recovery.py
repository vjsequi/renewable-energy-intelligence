"""Developer exercise for ST-07D and ST-09D. No publication or cloud access."""

from dataclasses import replace
from datetime import timedelta

import pytest

from services.intake.delivery import encode, reconcile
from services.intake.replay import restore
from tests.contract.test_replay import sample


@pytest.mark.parametrize("all_paths", [False, True], ids=["archive-loss", "common-loss"])
def test_original_source_limit_survives_archive_repair(start, all_paths):
    original = sample(start, "original", source=True)
    retry = replace(original, id="retry", at=start + timedelta(minutes=2))
    unrelated = sample(start, "another-site")
    confirmed = {original.id, retry.id, unrelated.id}
    first, later, other = map(encode, (original, retry, unrelated))

    # Duplicate the retry to preserve row counts. Even three matching exports
    # cannot establish membership without the independently confirmed IDs.
    damaged = [later, other, later]
    intact = [first, later, other]
    live = damaged if all_paths else intact
    gap = reconcile(live, live, damaged, confirmed=confirmed)
    assert not gap.complete
    assert gap.missing_archive == {original.id}
    assert gap.missing_changes == gap.missing_warehouse == ({original.id} if all_paths else set())

    # Supply the missing confirmed bytes from the fixture and reconcile again
    # before invoking the eligibility filter, which assumes complete input.
    repaired = [*damaged, first]
    assert reconcile(intact, intact, repaired, confirmed=confirmed).complete
    expiry = start + timedelta(hours=4)
    limits = {original.id: expiry, retry.id: expiry + timedelta(minutes=2)}
    before = restore(repaired, expiry - timedelta(microseconds=1), limits)
    assert {r.id for r in before.receipts} == confirmed
    assert len(before.receipts) == len(confirmed)
    assert not before.withheld
    expired = restore(repaired, expiry, limits)
    assert expired.receipts == (unrelated,)
    assert expired.withheld == {original.id: "expired", retry.id: "expired"}
