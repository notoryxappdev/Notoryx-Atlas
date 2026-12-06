from notoryx_atlas.csv_import import dataset_from_csv, nodes_from_csv, observations_from_csv

def test_imports_normalized_csv_sections():
    dataset = dataset_from_csv(
        "node_id,protocol,latitude,longitude,location_accuracy_m,confidence,observed_at\na,meshcore,41,-72,,,0.8,t1\n",
        "source,target,quality,observed_at\na,b,0.7,t1\n",
        "node_id,received,observed_at,source,confidence,kind\na,True,t1,field,1.0,measured\n",
    )
    assert dataset.nodes[0].node_id == "a"
    assert dataset.links[0].quality == 0.7
    assert dataset.observations[0].received is True

def test_optional_coordinates_must_be_paired_by_model():
    import pytest
    with pytest.raises(ValueError, match="provided together"):
        nodes_from_csv("node_id,protocol,latitude,longitude,location_accuracy_m,confidence,observed_at\na,meshcore,41,,,,1,t1\n")

def test_received_rejects_ambiguous_values():
    import pytest
    with pytest.raises(ValueError, match="received"):
        observations_from_csv("node_id,received,observed_at,source,confidence,kind\na,yes,t1,field,1,measured\n")
