from datetime import timedelta


def test_c21_c80_no_stale_promotion(start):
    from services.summary.publish import Cache

    cache = Cache()
    a = cache.reserve("scope")
    b = cache.reserve("scope")
    assert cache.publish("scope", b, [42], start + timedelta(seconds=5))
    assert not cache.publish("scope", a, [0], start + timedelta(seconds=15))
    assert cache.read("scope", start) == [42]
    assert cache.read("scope", start + timedelta(seconds=5)) is None
    assert cache.read("other", start) is None
