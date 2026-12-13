from notoryx_atlas.models import Observation
from notoryx_atlas.source_quality import source_quality_summaries


def observation(source, received, kind, at):
    return Observation("node", received, at, source, 1.0, kind)


def test_summaries_include_only_measured_observations():
    items = [
        observation("collector-a", True, "measured", "2026-01-01T00:00:00Z"),
        observation("collector-a", False, "measured", "2026-01-02T00:00:00Z"),
        observation("collector-a", True, "predicted", "2026-01-03T00:00:00Z"),
        observation("collector-b", True, "measured", "2026-01-01T00:00:00-05:00"),
    ]
    result = source_quality_summaries(items)
    assert [item.source for item in result] == ["collector-a", "collector-b"]
    assert result[0].measured_count == 2
    assert result[0].received_count == 1
    assert result[0].success_ratio == 0.5
    assert result[0].latest_measured_at == "2026-01-02T00:00:00Z"
    assert result[1].latest_measured_at == "2026-01-01T05:00:00Z"


def test_empty_input_returns_empty_summaries():
    assert source_quality_summaries([]) == []
