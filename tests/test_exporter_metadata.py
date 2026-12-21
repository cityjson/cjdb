import json

from cjdb.modules.exporter import Exporter


class _Cursor:
    def __init__(self, row):
        self.row = row

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        pass

    def execute(self, query):
        pass

    def fetchone(self):
        return self.row


class _Connection:
    def __init__(self, row):
        self.row = row

    def cursor(self, cursor_factory=None):
        return _Cursor(self.row)


def _base_row(**overrides):
    row = {
        "id": 1,
        "source_file": "input.city.jsonl",
        "version": "2.0",
        "metadata": {"referenceSystem": "urn:ogc:def:crs:EPSG::7415"},
        "transform": None,
        "geometry_templates": None,
        "srid": 7415,
        "extensions": None,
        "extra_properties": None,
        "started_at": None,
        "finished_at": None,
        "bbox": None,
    }
    row.update(overrides)
    return row


def test_get_metadata_uses_version_column_and_preserves_source_metadata():
    row = _base_row(
        metadata={
            "citymodelIdentifier": "3DBAG",
            "datasetTitle": "3D BAG tile",
            "referenceSystem": "urn:ogc:def:crs:EPSG::7415",
        },
        extensions={"Energy": {"url": "https://example.org/energy.json"}},
        geometry_templates={"vertices-templates": [], "templates": []},
        extra_properties={"+exProp": "exVal"},
    )
    exporter = Exporter(_Connection(row), "cjdb", "", "out.jsonl")
    metadata = json.loads(exporter.get_metadata())

    assert metadata["version"] == "2.0"
    assert metadata["metadata"]["citymodelIdentifier"] == "3DBAG"
    assert metadata["metadata"]["datasetTitle"] == "3D BAG tile"
    assert metadata["metadata"]["referenceSystem"] == "urn:ogc:def:crs:EPSG::7415"
    assert metadata["extensions"] == row["extensions"]
    assert metadata["geometry-templates"] == row["geometry_templates"]
    assert metadata["+exProp"] == "exVal"


def test_get_metadata_falls_back_to_srid_for_reference_system():
    row = _base_row(metadata={"citymodelIdentifier": "x"}, srid=28992)
    exporter = Exporter(_Connection(row), "cjdb", "", "out.jsonl")
    metadata = json.loads(exporter.get_metadata())

    assert metadata["version"] == "2.0"
    assert metadata["metadata"]["referenceSystem"] == (
        "https://www.opengis.net/def/crs/EPSG/0/28992"
    )
    assert "extensions" not in metadata
    assert "geometry-templates" not in metadata
