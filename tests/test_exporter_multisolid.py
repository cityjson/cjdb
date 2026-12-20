import importlib

# The repository's tests directory shadows the top-level ``cjdb`` module when
# running pytest from the project root in some layouts; import explicitly.
exporter = importlib.import_module("cjdb.modules.exporter")


def _ring(coords):
    return [list(c) for c in coords]


def _surface(coords):
    return [_ring(coords)]


def _solid(origin=(0.0, 0.0, 0.0)):
    x, y, z = origin
    return [
        _surface([(x, y, z), (x + 1, y, z), (x, y + 1, z)]),
        _surface([(x, y, z), (x, y + 1, z), (x, y, z + 2)]),
    ]


def test_reference_vertices_for_multisolid_and_compositesolid():
    geometries = [
        {
            "type": "MultiSolid",
            "lod": "2.2",
            "boundaries": [_solid((10.0, 20.0, 30.0)), _solid((15.0, 25.0, 35.0))],
        },
        {
            "type": "CompositeSolid",
            "lod": "2.2",
            "boundaries": [_solid((40.0, 50.0, 60.0))],
        },
    ]
    translate = [10.0, 20.0, 30.0]
    result, vertices = exporter.reference_vertices_in_cjf(
        geometries, 3, translate, offset=5
    )
    # 2 solids * 2 surfaces * 3 vertices + 1 solid * 2 surfaces * 3 vertices = 18
    assert len(vertices) == 18
    # Every boundary leaf is rewritten to a sequential vertex index starting at offset 5.
    flat = []

    def collect(value):
        if isinstance(value, list):
            for child in value:
                if isinstance(child, list):
                    collect(child)
                else:
                    flat.append(child)

    for geometry in result:
        collect(geometry["boundaries"])
    assert flat == list(range(5, 23))
    assert vertices[0] == [0, 0, 0]  # (10, 20, 30) - translate
    assert vertices[1] == [1000, 0, 0]
    assert vertices[6] == [5000, 5000, 5000]  # second solid's first vertex
    assert vertices[12] == [30000, 30000, 30000]  # composite solid's first vertex


def test_reference_vertices_leaves_input_geometries_untouched():
    geometries = [{"type": "MultiSolid", "lod": "2.2", "boundaries": [_solid()]}]
    translate = [0.0, 0.0, 0.0]
    result, vertices = exporter.reference_vertices_in_cjf(geometries, 3, translate)
    assert len(vertices) == 6
    # Original geometry still has coordinates, not rewritten indices.
    assert exporter.is_coordinate(geometries[0]["boundaries"][0][0][0][0])
    assert not exporter.is_coordinate(result[0]["boundaries"][0][0][0][0])


def test_set_min_bbox_includes_multisolid_and_surface_geometries():
    exp = exporter.Exporter(None, "schema", None, None)
    exp.data = {
        1: {
            "geometry": [
                {
                    "type": "MultiSolid",
                    "lod": "2.2",
                    "boundaries": [
                        _solid((10.0, -5.0, 2.0)),
                        _solid((-3.0, 7.0, 4.0)),
                    ],
                }
            ]
        },
        2: {
            "geometry": [
                {
                    "type": "MultiSurface",
                    "lod": "1.2",
                    "boundaries": [_surface([(100.0, 200.0, -1.0), (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)])],
                }
            ]
        },
    }
    exp.set_min_bbox()
    assert exp.bboxmin == [-3.0, -5.0, -1.0]


def test_set_min_bbox_skips_objects_without_geometry_or_boundaries():
    exp = exporter.Exporter(None, "schema", None, None)
    exp.data = {
        1: {"geometry": None},
        2: {"geometry": [{"type": "MultiPoint", "lod": "1", "boundaries": [[1.0, 2.0, 3.0]]}]},
    }
    exp.set_min_bbox()
    assert exp.bboxmin == [1.0, 2.0, 3.0]
