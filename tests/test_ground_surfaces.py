from shapely.geometry import MultiPolygon, Polygon

from cjdb.modules.geometric import get_ground_geometry, get_ground_surfaces


def square(x, y, z):
    return Polygon([(x, y, z), (x + 1, y, z), (x + 1, y + 1, z), (x, y + 1, z)])


def test_single_horizontal_surface_is_selected():
    surfaces = get_ground_surfaces([square(0, 0, 10)])

    assert len(surfaces) == 1
    assert surfaces[0].bounds == (0.0, 0.0, 1.0, 1.0)


def test_multiple_surfaces_at_minimum_height_are_all_selected():
    surfaces = get_ground_surfaces(
        [square(0, 0, 0), square(5, 0, 0), square(0, 0, 5)]
    )

    assert len(surfaces) == 2
    assert {surface.bounds for surface in surfaces} == {
        (0.0, 0.0, 1.0, 1.0),
        (5.0, 0.0, 6.0, 1.0),
    }


def test_ground_geometry_is_created_for_single_lod2_surface():
    geometry = {
        "type": "Polygon",
        "lod": "2.2",
        "boundaries": [
            [[0.0, 0.0, 10.0], [1.0, 0.0, 10.0], [1.0, 1.0, 10.0], [0.0, 1.0, 10.0]]
        ],
    }

    result = get_ground_geometry([geometry], "obj-1")

    assert isinstance(result, MultiPolygon)
    assert result.bounds == (0.0, 0.0, 1.0, 1.0)
