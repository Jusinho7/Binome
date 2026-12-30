import json
from typing import cast
from functools import lru_cache

from ..views.localization import localization
from .user_data import existing_data_file, user_data_file


class LanguageStore:
    def __init__(self) -> None:
        self.path = user_data_file("language.json")

    def save(self, language: str) -> None:
        supported_languages = {
            code for code, _ in localization().available_languages()
        }
        if language not in supported_languages:
            raise ValueError(f"Unsupported language: {language}")

        self.path.parent.mkdir(parents=True, exist_ok=True)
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
        read_path = existing_data_file("language.json")
        if not read_path.exists():
            return

        try:
            saved = json.loads(read_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid saved language file: {read_path}"
            ) from error

        if not isinstance(saved, dict):
            raise ValueError(
                f"Invalid saved language data in {read_path}"
            )

        saved_data = cast(dict[str, object], saved)
        language = saved_data.get("language")
        if not isinstance(language, str):
            raise ValueError(f"Missing language code in {read_path}")

        supported_languages = {
            code for code, _ in localization().available_languages()
        }
        if language not in supported_languages:
            raise ValueError(
                f"Unsupported saved language {language!r} in {read_path}"
            )

        localization().set_language(language)


@lru_cache(maxsize=1)
def language_store() -> LanguageStore:
    return LanguageStore()
