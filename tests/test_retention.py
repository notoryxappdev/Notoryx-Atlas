from notoryx_atlas.models import Observation
from notoryx_atlas.retention import partition_observations


def obs(kind, at, node="n"):
    return Observation(node, True, at, "test", 1.0, kind)


def test_cutoff_is_exclusive_and_order_is_preserved():
    old = obs("measured", "2026-01-01T00:00:00Z")
    edge = obs("measured", "2026-01-02T00:00:00Z")
    new = obs("inferred", "2026-01-03T00:00:00Z")
    result = partition_observations([old, edge, new], before="2026-01-02T00:00:00Z")
    assert result.expired == (old,)
    assert result.retained == (edge, new)


def test_kind_scope_can_protect_non_measured_records():
    measured = obs("measured", "2026-01-01T00:00:00Z")
    inferred = obs("inferred", "2026-01-01T00:00:00Z")
    result = partition_observations(
        [measured, inferred], before="2026-01-02T00:00:00Z", kinds={"measured"}
    )
    assert result.expired == (measured,)
    assert result.retained == (inferred,)


def test_empty_kind_scope_expires_nothing():
    item = obs("measured", "2026-01-01T00:00:00Z")
    result = partition_observations([item], before="2026-01-02T00:00:00Z", kinds=[])
    assert result.expired == ()
    assert result.retained == (item,)
