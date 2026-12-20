import csv
from functools import lru_cache
from pathlib import Path

import arabic_reshaper
import pygame
import pygame.freetype
from bidi.algorithm import get_display

from .base import ORBITRON_FONT_PATH


_CSV_PATH = (
    Path(__file__).resolve().parent.parent
    / "assets"
    / "interface_translations.csv"
)
_current_language = "en"


@lru_cache(maxsize=1)
def _load_catalog() -> tuple[list[str], dict[str, dict[str, str]]]:
    with _CSV_PATH.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None or reader.fieldnames[0] != "key":
            raise ValueError(f"Invalid translation CSV header: {_CSV_PATH}")

        languages = list(reader.fieldnames[1:])
        catalog: dict[str, dict[str, str]] = {}
        for row in reader:
            key = row.get("key")
            if (
                not key
                or key in catalog
            ):
                raise ValueError(
                    f"Invalid or duplicate translation key: {key}"
                )
            translations: dict[str, str] = {}
            for language in languages:
                value = row.get(language)
                if value is None or not value.strip():
                    raise ValueError(
                        f"Missing translation for {key!r} in {language!r}"
                    )
                translations[language] = value
            catalog[key] = translations

    if "language_name" not in catalog:
        raise ValueError("The translation CSV must include language_name")
    return languages, catalog


def available_languages() -> tuple[tuple[str, str], ...]:
    languages, catalog = _load_catalog()
    names = catalog["language_name"]
    return tuple((code, names[code]) for code in languages)


def current_language() -> str:
    return _current_language


def current_language_name() -> str:
    _, catalog = _load_catalog()
    return catalog["language_name"][_current_language]


def set_language(language: str) -> None:
    languages, _ = _load_catalog()
    if language not in languages:
        raise ValueError(f"Unsupported language: {language}")
    global _current_language
    _current_language = language


def translate(key: str) -> str:
    _, catalog = _load_catalog()
    try:
        return catalog[key][_current_language]
    except KeyError as error:
        raise KeyError(
            f"Missing translation for {key!r} in {_current_language!r}"
        ) from error


@lru_cache(maxsize=32)
def _freetype_font(font_path: str, size: int) -> pygame.freetype.Font:
    return pygame.freetype.Font(font_path, size)


@lru_cache(maxsize=4096)
def _font_has_glyph(font_path: str, size: int, character: str) -> bool:
    metrics = _freetype_font(font_path, size).get_metrics(character)
    return bool(metrics and metrics[0] is not None)


def _fallback_family(character: str) -> str:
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
    if _current_language == "ja" or 0x3040 <= codepoint <= 0x30FF:
        return "Noto Sans CJK JP"
    if _current_language == "ko" or 0xAC00 <= codepoint <= 0xD7AF:
        return "Noto Sans CJK KR"
    if _current_language == "zh" or 0x4E00 <= codepoint <= 0x9FFF:
        return "Noto Sans CJK SC"
    return "DejaVu Sans"


@lru_cache(maxsize=32)
def _system_font(family: str, size: int) -> pygame.font.Font:
    return pygame.font.SysFont(family, size)


def _font_for_character(
    orbitron_font: pygame.font.Font,
    character: str,
) -> pygame.font.Font:
    size = orbitron_font.get_height()
    orbitron_path = str(ORBITRON_FONT_PATH)
    if _font_has_glyph(orbitron_path, size, character):
        return orbitron_font

    family = _fallback_family(character)
    fallback_path = pygame.font.match_font(family)
    if fallback_path is None:
        raise RuntimeError(
            f"Required fallback font is not installed: {family}"
        )
    if not _font_has_glyph(fallback_path, size, character):
        raise ValueError(
            f"Font {family!r} does not contain required character "
            f"{character!r}"
        )
    return _system_font(family, size)


def _font_runs(
    font: pygame.font.Font,
    text: str,
) -> list[tuple[pygame.font.Font, str]]:
    runs: list[tuple[pygame.font.Font, str]] = []
    for character in text:
        selected_font = _font_for_character(font, character)
        if runs and runs[-1][0] is selected_font:
            previous_font, previous_text = runs[-1]
            runs[-1] = (previous_font, previous_text + character)
        else:
            runs.append((selected_font, character))
    return runs


def render_text(
    font: pygame.font.Font,
    text: str,
    color: tuple[int, int, int],
) -> pygame.Surface:
    rendered = text
    if any(0x0600 <= ord(character) <= 0x06FF for character in rendered):
        rendered = get_display(arabic_reshaper.reshape(rendered))

    rendered_runs = [
        (run_font, run_font.render(run, True, color))
        for run_font, run in _font_runs(font, rendered)
    ]
    if not rendered_runs:
        return font.render("", True, color)

    baseline = max(run_font.get_ascent() for run_font, _ in rendered_runs)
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

    result = pygame.Surface((max(1, x), max(1, line_height)), pygame.SRCALPHA)
    for (_, surface), position in zip(rendered_runs, positions):
        result.blit(surface, position)
    return result
