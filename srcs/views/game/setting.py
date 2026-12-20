from dataclasses import dataclass
from typing import NamedTuple, TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from .setting_other import Setting

from ..localization import translate
from ..son import son
from .setting_widgets import (
    draw_theme_swatch,
    draw_toggle,
)


@dataclass
class GeneralPreferences:
    """Persistent options shown in the General settings panel."""

    ghost_difficulty: int = 1
    show_fps: bool = True
    autosave: bool = True

    def reset(self) -> None:
        self.ghost_difficulty = 1
        self.show_fps = True
        self.autosave = True


preferences = GeneralPreferences()


class Layout(NamedTuple):
    categories: list[pygame.Rect]
    panel: pygame.Rect
    rows: list[pygame.Rect]


class RowLayout(NamedTuple):
    text_limit: int
    value: pygame.Surface
    value_rect: pygame.Rect
    toggle: pygame.Rect | None
    swatch: pygame.Rect | None
    chevron_size: int
    left_chevron: tuple[int, int] | None
    right_chevron: tuple[int, int] | None
    left_hit: pygame.Rect | None
    right_hit: pygame.Rect | None


class SettingGeneralMixin:
    """General-tab behavior kept separate from the settings screen shell."""

    TEXT: tuple[int, int, int]
    MUTED: tuple[int, int, int]
    GOLD: tuple[int, int, int]
    ORANGE: tuple[int, int, int]
    WHITE: tuple[int, int, int]
    SOFT_ORANGE: tuple[int, int, int]
    BACKGROUND_PRESETS: tuple[
        tuple[
            str,
            tuple[int, int, int],
            tuple[int, int, int],
            tuple[int, int, int],
        ],
        ...,
    ]
    DIFFICULTY_KEYS: tuple[str, ...]
    GENERAL_ROW_COUNT: int

    screen: pygame.Surface
    preferences: GeneralPreferences
    background_index: int
    row_index: int

    def _px(self, base: int, minimum: int = 8) -> int:
        del base, minimum
        raise NotImplementedError

    def _text(
        self,
        text: str,
        size: int,
        color: tuple[int, int, int],
        bold: bool = False,
        max_width: int = 0,
        min_size: int = 8,
    ) -> pygame.Surface:
        del text, size, color, bold, max_width, min_size
        raise NotImplementedError

    def _on_off(self, enabled: bool) -> str:
        del enabled
        raise NotImplementedError

    def _theme_name(self) -> str:
        raise NotImplementedError

    def _draw_row_text(
        self,
        row: pygame.Rect,
        title: str,
        hint: str,
        limit: int,
    ) -> None:
        del row, title, hint, limit
        raise NotImplementedError

    def _draw_row_separator(self, row: pygame.Rect) -> None:
        del row
        raise NotImplementedError

    def _confirm(self) -> None:
        raise NotImplementedError

    def _row_content(
        self,
        index: int,
    ) -> tuple[str, str, str, bool | None]:
        general = self.preferences
        if index == 0:
            return (
                translate("settings.game_theme"),
                translate("settings.theme_hint"),
                self._theme_name(),
                None,
            )
        if index == 1:
            return (
                translate("settings.ghost_difficulty"),
                translate("settings.ghost_difficulty_hint"),
                translate(self.DIFFICULTY_KEYS[general.ghost_difficulty]),
                None,
            )
        if index == 2:
            return (
                translate("settings.show_fps"),
                translate("settings.show_fps_hint"),
                self._on_off(general.show_fps),
                general.show_fps,
            )
        return (
            translate("settings.autosave"),
            translate("settings.autosave_hint"),
            self._on_off(general.autosave),
            general.autosave,
        )

    def _row_layout(self, row: pygame.Rect, index: int) -> RowLayout:
        _, _, value_text, toggle_state = self._row_content(index)
        center_y = row.centery
        padding = 18
        size = self._px(21, 13)

        if toggle_state is not None:
            value = self._text(
                value_text,
                size,
                self.ORANGE if toggle_state else self.MUTED,
                bold=True,
            )
            toggle_height = max(18, int(row.height * 0.42))
            toggle = pygame.Rect(0, 0, int(toggle_height * 1.8), toggle_height)
            toggle.midright = (row.right - padding, center_y)
            value_rect = value.get_rect(midright=(toggle.left - 12, center_y))
            hit = value_rect.union(toggle).inflate(10, 10)
            return RowLayout(
                value_rect.left - row.left - 40,
                value,
                value_rect,
                toggle,
                None,
                0,
                None,
                None,
                None,
                hit,
            )

        value = self._text(value_text, size, self.TEXT, bold=True)
        right_edge = row.right - padding - 4
        swatch: pygame.Rect | None = None
        if index == 0:
            side = int(row.height * 0.56)
            swatch = pygame.Rect(0, 0, side, side)
            swatch.midright = (right_edge, center_y)
            right_edge = swatch.left - 20
        chevron = max(5, int(row.height * 0.11))
        right_center = (right_edge - chevron, center_y)
        value_rect = value.get_rect(
            midright=(right_center[0] - chevron - 14, center_y)
        )
        left_center = (value_rect.left - 14 - chevron, center_y)
        hit_size = (2 * chevron + 18, row.height - 8)
        left_hit = pygame.Rect(0, 0, *hit_size)
        left_hit.center = left_center
        right_hit = pygame.Rect(0, 0, *hit_size)
        right_hit.midright = (right_center[0] + chevron + 9, center_y)
        right_hit = right_hit.union(value_rect.inflate(8, 8))
        return RowLayout(
            left_center[0] - chevron - row.left - 30,
            value,
            value_rect,
            None,
            swatch,
            chevron,
            left_center,
            right_center,
            left_hit,
            right_hit,
        )

    def _draw_general(self, layout: Layout) -> None:
        for index, row in enumerate(layout.rows):
            selected = index == self.row_index
            if selected:
                highlight = pygame.Surface(row.size, pygame.SRCALPHA)
                highlight.fill((*self.ORANGE, 26))
                self.screen.blit(highlight, row.topleft)
                pygame.draw.line(
                    self.screen,
                    self.ORANGE,
                    row.topleft,
                    (row.left, row.bottom),
                    3,
                )
            title, hint, _, toggle_state = self._row_content(index)
            controls = self._row_layout(row, index)
            self._draw_row_text(row, title, hint, controls.text_limit)
            if controls.toggle is not None:
                self.screen.blit(controls.value, controls.value_rect)
                draw_toggle(
                    self.screen,
                    controls.toggle,
                    bool(toggle_state),
                    self.ORANGE,
                )
            else:
                self.screen.blit(controls.value, controls.value_rect)
                if controls.swatch is not None:
                    _, background, wall, _ = self.BACKGROUND_PRESETS[
                        self.background_index
                    ]
                    draw_theme_swatch(
                        self.screen,
                        controls.swatch,
                        background,
                        wall,
                        self.ORANGE,
                    )
            self._draw_row_separator(row)

    def _adjust_row(self, index: int, direction: int) -> None:
        general = self.preferences
        if index == 0:
            self.background_index = (
                self.background_index + direction
            ) % len(self.BACKGROUND_PRESETS)
        elif index == 1:
            general.ghost_difficulty = (
                general.ghost_difficulty + direction
            ) % len(self.DIFFICULTY_KEYS)
        elif index == 2:
            general.show_fps = not general.show_fps
        else:
            general.autosave = not general.autosave
        son.play_choice()

    def _general_key(self, key: int) -> None:
        if key == pygame.K_UP:
            self.row_index = (self.row_index - 1) % self.GENERAL_ROW_COUNT
            son.play_scroll()
        elif key == pygame.K_DOWN:
            self.row_index = (self.row_index + 1) % self.GENERAL_ROW_COUNT
            son.play_scroll()
        elif key == pygame.K_LEFT:
            self._adjust_row(self.row_index, -1)
        elif key == pygame.K_RIGHT:
            self._adjust_row(self.row_index, 1)
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._confirm()


__all__ = [
    "GeneralPreferences",
    "Layout",
    "RowLayout",
    "Setting",
    "SettingGeneralMixin",
    "preferences",
]


def __getattr__(name: str):
    if name == "Setting":
        from .setting_other import Setting

        return Setting
    raise AttributeError(name)
