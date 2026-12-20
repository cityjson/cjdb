import importlib

utils = importlib.import_module("cjdb.modules.utils")
geometric = importlib.import_module("cjdb.modules.geometric")
importer_module = importlib.import_module("cjdb.modules.importer")
models_module = importlib.import_module("cjdb.model.sqlalchemy_models")


def test_transform_is_optional_for_cityjson_objects():
    assert utils.is_cityjson_object(
        {"type": "CityJSON", "version": "2.0", "CityObjects": {}, "vertices": []}
    )
    assert utils.is_cityjson_object(
        {"type": "CityJSON", "version": "1.1", "transform": {"scale": [1, 1, 1]}}
    )
    assert not utils.is_cityjson_object({"type": "CityJSONFeature", "version": "2.0"})
    assert not utils.is_cityjson_object({"version": "2.0"})
    assert not utils.is_cityjson_object(["not", "a", "dict"])


def test_transform_vertex_without_transform_returns_copy():
    vertex = [10.5, -20.25, 3.0]
    result = geometric.transform_vertex(vertex, None)
    assert result == vertex
    assert result is not vertex
    result[0] = 999.0
    assert vertex == [10.5, -20.25, 3.0]


def test_transform_vertex_with_transform_is_unchanged():
    result = geometric.transform_vertex(
        [10, 20, 30],
        {"scale": [0.1, 0.01, 0.001], "translate": [100.0, 200.0, 300.0]},
    )
    assert result == [101.0, 200.2, 300.03]


def test_import_process_line_accepts_uncompressed_feature():
    importer = importer_module.Importer(
        engine=None,
        filepath="uncompressed.city.jsonl",
        db_schema="public",
        input_srid=None,
        indexed_attributes=[],
        partial_indexed_attributes=[],
        ignore_repeated_file=False,
        overwrite=False,
        transform=False,
        clustering=False,
    )
    feature = {
        "type": "CityJSONFeature",
        "id": "building-1",
        "CityObjects": {
            "building-1": {
                "type": "Building",
                "geometry": [
                    {
                        "type": "MultiSurface",
                        "lod": "1.2",
                        "boundaries": [[[0, 1, 2]]],
                    }
                ],
            }
        },
        "vertices": [[100.0, 200.0, 0.0], [110.0, 200.0, 0.0], [100.0, 210.0, 0.0]],
    }
    # Directly set up the per-file state that process_line relies on.
    importer.current = importer_module.SingleFileImport("uncompressed.city.jsonl")
    importer.current.source_srid = 7415
    importer.current.target_srid = 7415
    importer.current.cj_metadata = models_module.CjMetadataModel(
        version="2.0", transform=None, srid=7415
    )
    extensions_module = importlib.import_module("cjdb.modules.extensions")
    importer.current.extension_handler = extensions_module.ExtensionHandler(None)

    importer.process_line(feature)

    assert len(importer.current.city_objects) == 1
    city_object = importer.current.city_objects[0]
    assert city_object["object_id"] == "building-1"
    geometry = city_object["geometry"][0]
    # Uncompressed coordinates must be resolved as-is (no transform applied).
    assert geometry["boundaries"] == [[[[100.0, 200.0, 0.0], [110.0, 200.0, 0.0], [100.0, 210.0, 0.0]]]]
