from notoryx_atlas.adapters import ImportedDataset
from notoryx_atlas.diff import diff_datasets
from notoryx_atlas.models import Node, Link, Observation
import pytest

def node(name, confidence=1):
    return Node(name,"meshcore",None,None,None,confidence,"t1")

def test_snapshot_diff_reports_added_removed_and_changed_records():
    before = ImportedDataset("meshcore",(node("a"),node("b")),(Link("a","b","t1"),),(Observation("a",True,"t1","radio",1,"measured"),))
    after = ImportedDataset("meshcore",(node("a",0.5),node("c")),(Link("a","c","t2"),),(Observation("a",False,"t2","radio",1,"measured"),))
    result = diff_datasets(before,after)
    assert result.added_node_ids == ("c",)
    assert result.removed_node_ids == ("b",)
    assert result.changed_node_ids == ("a",)
    assert result.added_links == (Link("a","c","t2"),)
    assert result.removed_links == (Link("a","b","t1"),)
    assert len(result.added_observations) == len(result.removed_observations) == 1

def test_duplicate_link_counts_are_compared_as_multisets():
    link = Link("a","b","t1")
    a = ImportedDataset("x",(),(link,),( ))
    b = ImportedDataset("x",(),(link,link),())
    assert diff_datasets(a,b).added_links == (link,)

def test_duplicate_node_ids_are_rejected():
    data = ImportedDataset("x",(node("a"),node("a")),(),())
    with pytest.raises(ValueError, match="unique"):
        diff_datasets(data, data)
