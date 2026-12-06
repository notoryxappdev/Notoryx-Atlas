import pytest
from notoryx_atlas.adapters import ImportedDataset
from notoryx_atlas.models import Node, Link
from notoryx_atlas.merge import merge_datasets

def node(name, confidence=1.0):
    return Node(name, "meshcore", None, None, None, confidence, "t1")

def test_merge_combines_and_deduplicates_records():
    a = ImportedDataset("meshcore", (node("a"),), (Link("a","b","t1"),), ())
    b = ImportedDataset("meshcore", (node("a"), node("b")), (Link("a","b","t1"),), ())
    merged = merge_datasets([a,b])
    assert [n.node_id for n in merged.nodes] == ["a","b"]
    assert len(merged.links) == 1

def test_conflicting_nodes_require_explicit_policy():
    a = ImportedDataset("meshcore", (node("a", 0.5),), (), ())
    b = ImportedDataset("meshcore", (node("a", 0.9),), (), ())
    with pytest.raises(ValueError, match="conflicting node"):
        merge_datasets([a,b])
    assert merge_datasets([a,b], "last").nodes[0].confidence == 0.9
    assert merge_datasets([a,b], "first").nodes[0].confidence == 0.5

def test_merge_requires_input_and_valid_policy():
    with pytest.raises(ValueError):
        merge_datasets([])
    with pytest.raises(ValueError):
        merge_datasets([ImportedDataset("x",(),(),())], "overwrite")
