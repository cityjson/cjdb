from shapely.geometry import Polygon

from cjdb.modules.geometric import get_flattened_polygons_from_boundaries


def test_flattened_polygons_accepts_integer_coordinates():
    boundaries = [
        [[0, 0, 0], [2, 0, 0], [2, 1, 0], [0, 1, 0]]
    ]

    polygons = get_flattened_polygons_from_boundaries(boundaries)

    assert len(polygons) == 1
    assert isinstance(polygons[0], Polygon)
    assert polygons[0].bounds == (0.0, 0.0, 2.0, 1.0)


def test_flattened_polygons_accepts_mixed_numeric_coordinates():
    boundaries = [
        [[0, 0.0, 0], [2.5, 0, 0.0], [2.5, 1, 0], [0, 1, 0.0]]
    ]

    polygons = get_flattened_polygons_from_boundaries(boundaries)

    assert len(polygons) == 1
    assert polygons[0].bounds == (0.0, 0.0, 2.5, 1.0)
