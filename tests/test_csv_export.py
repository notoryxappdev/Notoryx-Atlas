import csv
from io import StringIO
from notoryx_atlas.adapters import ImportedDataset
from notoryx_atlas.csv_export import links_to_csv, nodes_to_csv, observations_to_csv
from notoryx_atlas.models import Link, Node, Observation

def sample():
    return ImportedDataset("meshcore",
        (Node("b","meshcore",None,None,None,1.0,"t2"), Node("a","meshcore",41.0,-73.0,5.0,0.8,"t1")),
        (Link("a","b","t3",0.7),),
        (Observation("a",True,"t4","field",0.9,"measured"),))

def test_nodes_sorted_and_columns_stable():
    rows = list(csv.reader(StringIO(nodes_to_csv(sample()))))
    assert rows[0][0] == "node_id"
    assert [row[0] for row in rows[1:]] == ["a","b"]

def test_links_and_observations_export():
    assert list(csv.reader(StringIO(links_to_csv(sample()))))[1] == ["a","b","0.7","t3"]
    assert list(csv.reader(StringIO(observations_to_csv(sample()))))[1] == ["a","True","t4","field","0.9","measured"]

def test_empty_dataset_has_headers():
    empty = ImportedDataset("meshcore", (), (), ())
    assert nodes_to_csv(empty).count("\n") == 1
    assert links_to_csv(empty).count("\n") == 1
    assert observations_to_csv(empty).count("\n") == 1
