import json
from pathlib import Path

from cjdb.modules.geometric import resolve


def test_resolve_multisolid_boundaries():
    feature = json.loads(
        (Path(__file__).parent / "files" / "no_cityjson_obj.city.jsonl")
        .read_text()
        .splitlines()[0]
    )
    geometry = feature["CityObjects"]["id-1"]["geometry"][0]
    vertices = feature["vertices"]

    resolved = resolve(geometry, vertices, inplace=False)

    first_ring = resolved["boundaries"][0][0][0][0]
    assert first_ring[0] == [0.0, 0.0, 0.0]
    assert first_ring[1] == [0.0, 1000.0, 0.0]
    assert first_ring[3] == [1000.0, 0.0, 0.0]
    assert geometry["boundaries"][0][0][0][0] == [0, 1, 2, 3]


def test_resolve_inplace_returns_same_geometry():
    geometry = {
        "type": "MultiSolid",
        "lod": "1",
        "boundaries": [[[[[0, 1, 2]]]]],
    }
    vertices = [[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]

    resolved = resolve(geometry, vertices)

    assert resolved is geometry
    assert geometry["boundaries"] == [[[[[[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [0.0, 1.0, 0.0]]]]]]
