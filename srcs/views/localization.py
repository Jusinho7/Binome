import csv
from functools import lru_cache
from pathlib import Path

import arabic_reshaper
import pygame
import pygame.freetype
from bidi.algorithm import get_display

from .base import font_loader


class Localization:
    def __init__(self) -> None:
        self._catalog_path = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "interface_translations.csv"
        )
        self._current_language = "en"
        self._catalog: (
            tuple[list[str], dict[str, dict[str, str]]] | None
        ) = None

    def _load_catalog(self) -> tuple[list[str], dict[str, dict[str, str]]]:
        if self._catalog is not None:
            return self._catalog

        with self._catalog_path.open(encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames is None or reader.fieldnames[0] != "key":
                raise ValueError(
                    f"Invalid translation CSV header: {self._catalog_path}"
                )

            languages = list(reader.fieldnames[1:])
            catalog: dict[str, dict[str, str]] = {}
            for row in reader:
                key = row.get("key")
                if not key or key in catalog:
                    raise ValueError(
                        f"Invalid or duplicate translation key: {key}"
                    )
                translations: dict[str, str] = {}
                for language in languages:
                    value = row.get(language)
                    if value is None or not value.strip():
                        raise ValueError(
                            f"Missing translation for {key!r} "
                            f"in {language!r}"
                        )
                    translations[language] = value
                catalog[key] = translations

        if "language_name" not in catalog:
            raise ValueError(
                "The translation CSV must include language_name"
            )
        self._catalog = (languages, catalog)
        return self._catalog

    def available_languages(self) -> tuple[tuple[str, str], ...]:
        languages, catalog = self._load_catalog()
        names = catalog["language_name"]
        return tuple((code, names[code]) for code in languages)

    def current_language(self) -> str:
        return self._current_language

    def current_language_name(self) -> str:
        _, catalog = self._load_catalog()
        return catalog["language_name"][self._current_language]

    def set_language(self, language: str) -> None:
        languages, _ = self._load_catalog()
        if language not in languages:
            raise ValueError(f"Unsupported language: {language}")
        self._current_language = language

    def translate(self, key: str) -> str:
        _, catalog = self._load_catalog()
        try:
            return catalog[key][self._current_language]
        except KeyError as error:
            raise KeyError(
                f"Missing translation for {key!r} "
                f"in {self._current_language!r}"
            ) from error


class TextRenderer:
    def __init__(self, languages: Localization) -> None:
        self.languages = languages

    @lru_cache(maxsize=32)
    def _freetype_font(
        self,
        font_path: str,
        size: int,
    ) -> pygame.freetype.Font:
        return pygame.freetype.Font(font_path, size)

    @lru_cache(maxsize=4096)
    def _font_has_glyph(
        self,
        font_path: str,
        size: int,
        character: str,
    ) -> bool:
        metrics = self._freetype_font(font_path, size).get_metrics(character)
        return bool(metrics and metrics[0] is not None)

    def _fallback_family(self, character: str) -> str:
        codepoint = ord(character)
        if any(
            start <= codepoint <= end
            for start, end in (
                (0x0600, 0x06FF),
                (0xFB50, 0xFDFF),
                (0xFE70, 0xFEFF),
            )
        ):
            return "Noto Naskh Arabic"
        language = self.languages.current_language()
        if language == "ja" or 0x3040 <= codepoint <= 0x30FF:
            return "Noto Sans CJK JP"
        if language == "ko" or 0xAC00 <= codepoint <= 0xD7AF:
            return "Noto Sans CJK KR"
        if language == "zh" or 0x4E00 <= codepoint <= 0x9FFF:
            return "Noto Sans CJK SC"
        return "DejaVu Sans"

    @lru_cache(maxsize=32)
    def _system_font(self, family: str, size: int) -> pygame.font.Font:
        return pygame.font.SysFont(family, size)

    def _font_for_character(
        self,
        orbitron_font: pygame.font.Font,
        character: str,
    ) -> pygame.font.Font:
        size = orbitron_font.get_height()
        orbitron_path = str(font_loader().path)
        if self._font_has_glyph(orbitron_path, size, character):
            return orbitron_font

        family = self._fallback_family(character)
        fallback_path = pygame.font.match_font(family)
        if fallback_path is None:
            raise RuntimeError(
                f"Required fallback font is not installed: {family}"
            )
        if not self._font_has_glyph(fallback_path, size, character):
            raise ValueError(
                f"Font {family!r} does not contain required character "
                f"{character!r}"
            )
        return self._system_font(family, size)

    def _font_runs(
        self,
        font: pygame.font.Font,
        text: str,
    ) -> list[tuple[pygame.font.Font, str]]:
        runs: list[tuple[pygame.font.Font, str]] = []
        for character in text:
            selected_font = self._font_for_character(font, character)
            if runs and runs[-1][0] is selected_font:
                previous_font, previous_text = runs[-1]
                runs[-1] = (previous_font, previous_text + character)
            else:
                runs.append((selected_font, character))
        return runs

    def render(
        self,
        font: pygame.font.Font,
        text: str,
        color: tuple[int, int, int],
    ) -> pygame.Surface:
        rendered = text
        if any(
            0x0600 <= ord(character) <= 0x06FF
            for character in rendered
        ):
            rendered = get_display(arabic_reshaper.reshape(rendered))

        rendered_runs = [
            (run_font, run_font.render(run, True, color))
            for run_font, run in self._font_runs(font, rendered)
        ]
        if not rendered_runs:
            return font.render("", True, color)

        baseline = max(
            run_font.get_ascent() for run_font, _ in rendered_runs
        )
        line_height = max(
            baseline + max(0, -run_font.get_descent())
            for run_font, _ in rendered_runs
        )
        positions: list[tuple[int, int]] = []
        x = 0
        for run_font, surface in rendered_runs:
            y = baseline - run_font.get_ascent()
            positions.append((x, y))
            x += surface.get_width()
            line_height = max(line_height, y + surface.get_height())

        result = pygame.Surface(
            (max(1, x), max(1, line_height)),
            pygame.SRCALPHA,
        )
        for (_, surface), position in zip(rendered_runs, positions):
            result.blit(surface, position)
        return result


@lru_cache(maxsize=1)
def localization() -> Localization:
    return Localization()


@lru_cache(maxsize=1)
def text_renderer() -> TextRenderer:
    return TextRenderer(localization())
