import json

import requests

from cjdb.logger import logger


class ExtensionHandler:
    def __init__(self, extensions):
        self.full_definitions = {}
        self.extra_root_properties = []
        self.extra_attributes = {}
        self.extra_city_objects = []

        if extensions:
            self.get_extensions(extensions)

    def get_extensions(self, extensions):
        for ext_name, content in extensions.items():
            url = content.get("url")
            if not url:
                continue
            try:
                resp = requests.get(url, timeout=10)
            except requests.exceptions.RequestException as e:
                logger.error(e)
                continue

            if not resp or resp.status_code != 200:
                logger.error(
                    "Extension url: %s did not return a correct response", url
                )
                continue

            try:
                ext_definition = json.loads(resp.text)
            except ValueError as e:
                logger.error(
                    "Extension url: %s did not provide a correct json"
                    " schema: %s",
                    url,
                    e,
                )
                continue

            if not isinstance(ext_definition, dict):
                logger.error(
                    "Extension url: %s did not provide a json object schema", url
                )
                continue

            self.full_definitions[ext_name] = ext_definition
            for prop_name in ext_definition.get("extraRootProperties", []):
                self.extra_root_properties.append(prop_name)

            for obj_type, extra_attributes in ext_definition.get(
                "extraAttributes", {}
            ).items():
                if obj_type not in self.extra_attributes:
                    self.extra_attributes[obj_type] = []
                for attr_name in extra_attributes:
                    self.extra_attributes[obj_type].append(attr_name)

            for obj_type in ext_definition.get("extraCityObjects", []):
                self.extra_city_objects.append(obj_type)
