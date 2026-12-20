import json
import importlib

import pytest
import requests

extensions_module = importlib.import_module("cjdb.modules.extensions")
ExtensionHandler = extensions_module.ExtensionHandler


class FakeResponse:
    def __init__(self, status_code=200, payload=None, text=None):
        self.status_code = status_code
        self.text = text if text is not None else json.dumps(payload)


def _install_mock(monkeypatch, responses):
    calls = []

    def fake_get(url, timeout=10):
        calls.append((url, timeout))
        response = responses[url]
        if isinstance(response, Exception):
            raise response
        return response

    monkeypatch.setattr(extensions_module.requests, "get", fake_get)
    return calls


FULL_EXTENSION = {
    "type": "CityJSONExtension",
    "name": "Noise",
    "version": "1.0",
    "uri": "https://example.org/noise",
    "extraRootProperties": ["+noiseLevel"],
    "extraAttributes": {"Building": ["+noise"]},
    "extraCityObjects": ["NoiseBarrier"],
}


def test_failed_extension_does_not_stop_later_extensions(monkeypatch):
    responses = {
        "https://example.org/broken": FakeResponse(status_code=500, payload={}),
        "https://example.org/invalid-json": FakeResponse(status_code=200, text="{not json"),
        "https://example.org/network": requests.exceptions.ConnectionError("offline"),
        "https://example.org/noise": FakeResponse(payload=FULL_EXTENSION),
    }
    _install_mock(monkeypatch, responses)
    handler = ExtensionHandler(
        {
            "Broken": {"url": "https://example.org/broken"},
            "InvalidJson": {"url": "https://example.org/invalid-json"},
            "Network": {"url": "https://example.org/network"},
            "Noise": {"url": "https://example.org/noise"},
        }
    )

    assert handler.full_definitions == {"Noise": FULL_EXTENSION}
    assert handler.extra_root_properties == ["+noiseLevel"]
    assert handler.extra_attributes == {"Building": ["+noise"]}
    assert handler.extra_city_objects == ["NoiseBarrier"]


def test_extension_without_optional_arrays_is_accepted(monkeypatch):
    minimal = {"type": "CityJSONExtension", "name": "Minimal", "version": "1.0"}
    responses = {"https://example.org/minimal": FakeResponse(payload=minimal)}
    _install_mock(monkeypatch, responses)

    handler = ExtensionHandler({"Minimal": {"url": "https://example.org/minimal"}})

    assert handler.full_definitions == {"Minimal": minimal}
    assert handler.extra_root_properties == []
    assert handler.extra_attributes == {}
    assert handler.extra_city_objects == []


def test_non_object_extension_json_is_ignored(monkeypatch):
    responses = {"https://example.org/array": FakeResponse(payload=[1, 2, 3])}
    _install_mock(monkeypatch, responses)

    handler = ExtensionHandler({"Array": {"url": "https://example.org/array"}})

    assert handler.full_definitions == {}


def test_extension_without_url_is_skipped(monkeypatch):
    calls = _install_mock(monkeypatch, {})
    handler = ExtensionHandler({"NoUrl": {"version": "1.0"}})
    assert calls == []
    assert handler.full_definitions == {}
