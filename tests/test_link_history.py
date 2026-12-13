import pytest

from notoryx_atlas.link_history import link_quality_history
from notoryx_atlas.models import Link


def test_link_quality_history_groups_undirected_pairs_and_buckets():
    links = [
        Link("a", "b", "2026-01-01T00:00:01Z", 0.5),
        Link("b", "a", "2026-01-01T00:00:09Z", 1.0),
        Link("a", "b", "2026-01-01T00:01:01Z", 0.25),
        Link("a", "c", "2026-01-01T00:00:01Z", None),
    ]
    result = link_quality_history(links, 60)
    assert len(result) == 2
    assert result[0].source == "a" and result[0].target == "b"
    assert result[0].sample_count == 2
    assert result[0].mean_quality == 0.75
    assert result[1].minimum_quality == 0.25


def test_interval_must_be_positive_integer():
    with pytest.raises(ValueError):
        link_quality_history([], 0)
    with pytest.raises(ValueError):
        link_quality_history([], True)
