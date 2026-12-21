from pathlib import Path

import pytest
import yaml


def test_st08_fixture_isolation(fixture):
    path = Path("ops/identity.yaml")
    assert path.is_file()
    policy = yaml.safe_load(path.read_text())
    assert set(policy["generation"]) == set(fixture["sites"])
    assert len(set(policy["generation"].values())) == 6
    assert policy["test"]["providers"] == [] and not policy["build"]["release"]
    assert policy["private_stores"] and policy["encryption_at_rest"] == "google-managed"


def test_st08_scoped_key_rotation():
    from services.intake.identity import Bindings

    policy = Bindings("test", {"actor1": ("S01", "generation")})
    assert policy.resolve("actor1", "test", "generation", "S01") == "S01"
    policy.rotate("actor1", "actor2")
    for args in [
        ("actor1", "test", "generation", "S01"),
        ("actor2", "pilot", "generation", "S01"),
        ("actor2", "test", "generation", "W01"),
        ("actor2", "test", "forecast", "S01"),
    ]:
        with pytest.raises(PermissionError):
            policy.resolve(*args)
    assert policy.resolve("actor2", "test", "generation", "S01") == "S01"
    policy.available = False
    with pytest.raises(ConnectionError):
        policy.resolve("actor2", "test", "generation", "S01")
