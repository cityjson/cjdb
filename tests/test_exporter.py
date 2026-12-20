import json

from cjdb.modules.exporter import write_cjf


def test_write_cjf_includes_nested_children():
    data = {
        1: {
            "object_id": "building",
            "type": "Building",
            "attributes": None,
            "geometry": None,
        },
        2: {
            "object_id": "part",
            "type": "BuildingPart",
            "attributes": {"name": "part"},
            "geometry": [
                {
                    "type": "MultiSurface",
                    "lod": "2.2",
                    "boundaries": [[[[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]]],
                }
            ],
        },
        3: {
            "object_id": "installation",
            "type": "BuildingInstallation",
            "attributes": None,
            "geometry": None,
        },
    }
    relationships = {1: [2], 2: [3], 3: [None]}

    feature = json.loads(write_cjf(1, [2], data, relationships, [0.0, 0.0, 0.0]))

    assert feature["id"] == "building"
    assert set(feature["CityObjects"]) == {"building", "part", "installation"}
    assert feature["CityObjects"]["building"]["children"] == ["part"]
    assert feature["CityObjects"]["part"]["children"] == ["installation"]
    assert feature["CityObjects"]["part"]["parents"] == ["building"]
    assert feature["CityObjects"]["installation"]["parents"] == ["part"]
    assert len(feature["vertices"]) == 3
