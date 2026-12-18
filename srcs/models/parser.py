import json
from typing import Any

from pydantic import ValidationError

from .model import ConfigFile, ParseError


class ConfigParser:

    def check_duplicates(
            self, pairs: list[tuple[str, Any]]) -> dict[str, Any]:
        res: dict[str, Any] = {}
        for key, value in pairs:
            if key in res:
                print(f"{key} defined twice, keeping the first one")
            else:
                res[key] = value
        return res

    def handle_data(self, key: str, value: Any, config: ConfigFile) -> None:
        if key not in ConfigFile.model_fields:
            raise ParseError(f"unknown key: {key}")
        try:
            setattr(config, key, value)
        except ValidationError as e:
            raise ParseError(
                f"{key}: invalid value {value!r} ({e.errors()[0]['msg']})")

    def parse(self, path: str) -> ConfigFile:
        if not path.lower().endswith(".json"):
            raise ParseError(f"Path should be a .json file, got: {path}")

        config = ConfigFile()
        try:
            with open(path, "r", encoding="utf-8") as file:
                text = "".join(
                    "\n" if line.strip().startswith("#") else line
                    for line in file
                )
            data = json.loads(text, object_pairs_hook=self.check_duplicates)
        except json.JSONDecodeError as e:
            print(f"Invalid json file: {e}")
            return config
        except (OSError, UnicodeDecodeError) as e:
            print(f"File error: {e}")
            return config

        if not isinstance(data, dict):
            print("The file should contain a JSON object")
            return config

        for key, value in data.items():
            try:
                self.handle_data(key, value, config)
            except ParseError as e:
                print(e)

        return config
