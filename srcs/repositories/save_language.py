import json
from pathlib import Path
from typing import cast
from functools import lru_cache

from ..views.localization import localization


class LanguageStore:
    def __init__(self) -> None:
        self.path = Path(__file__).resolve().parents[2] / "language.json"

    def save(self, language: str) -> None:
        supported_languages = {
            code for code, _ in localization().available_languages()
        }
        if language not in supported_languages:
            raise ValueError(f"Unsupported language: {language}")

        self.path.write_text(
            json.dumps(
                {"language": language},
                ensure_ascii=False,
                indent=2,
            )
            + "\n",
            encoding="utf-8",
        )

    def load(self) -> None:
        if not self.path.exists():
            return

        try:
            saved = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid saved language file: {self.path}"
            ) from error

        if not isinstance(saved, dict):
            raise ValueError(
                f"Invalid saved language data in {self.path}"
            )

        saved_data = cast(dict[str, object], saved)
        language = saved_data.get("language")
        if not isinstance(language, str):
            raise ValueError(f"Missing language code in {self.path}")

        supported_languages = {
            code for code, _ in localization().available_languages()
        }
        if language not in supported_languages:
            raise ValueError(
                f"Unsupported saved language {language!r} in {self.path}"
            )

        localization().set_language(language)


@lru_cache(maxsize=1)
def language_store() -> LanguageStore:
    return LanguageStore()
