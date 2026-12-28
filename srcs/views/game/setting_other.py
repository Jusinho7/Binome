from typing import NamedTuple
import pygame
from ..base import BaseView
from ..localization import localization, text_renderer
from ..son import son
from .setting_audio import SettingAudio
from .setting_language import SettingLanguage
from ...repositories.save_audio import audio_store
from ...repositories.save_language import language_store
from .setting import (
    GeneralPreferences,
    Layout,
    SettingGeneralMixin,
    preferences,
)
from .setting_widgets import (
    Color,
    setting_widgets,
)


class FooterButton(NamedTuple):
    rect: pygame.Rect
    key: pygame.Surface
    label: pygame.Surface


class Setting(SettingGeneralMixin, BaseView):
    TEXT = (245, 238, 230)
    MUTED = (170, 160, 172)
    GOLD = (255, 200, 80)
    ORANGE = (255, 140, 40)
    WHITE = (255, 255, 255)

    BACKGROUND_PRESETS: tuple[
        tuple[
            str,
            tuple[int, int, int],
            tuple[int, int, int],
            tuple[int, int, int],
        ],
        ...,
    ] = (
        ("Midnight", (15, 15, 25), (50, 80, 255), (30, 40, 110)),
        ("Ocean", (8, 26, 45), (45, 160, 220), (20, 65, 105)),
        ("Forest", (12, 32, 24), (90, 190, 115), (35, 90, 55)),
        ("Sunset", (38, 20, 30), (245, 120, 70), (115, 45, 65)),
    )
    CATEGORY_KEYS = (
        "settings.general",
        "settings.graphics",
        "settings.audio",
        "settings.controls",
        "settings.language",
    )
    DIFFICULTY_KEYS = (
        "difficulty.easy",
        "difficulty.classic",
        "difficulty.hard",
    )
    GENERAL_ROW_COUNT = 4
    HEADER_HEIGHT = 62

    def __init__(
        self,
        size: tuple[int, int] = (800, 600),
        screen: pygame.Surface | None = None,
        sreen: pygame.Surface | None = None,
        sound_enabled: bool = True,
        background_index: int = 0,
        general: GeneralPreferences | None = None,
    ) -> None:
        super().__init__(
            size=size,
            screen=screen,
            sreen=sreen,
            caption=localization().translate("settings.title"),
        )
        background = self._load_background("setting_background.png")
        self._backdrop = background.copy()
        self._backdrop.blit(self._background_overlay(70), (0, 0))
        height = self.screen.get_height()
        self.font = self._font(min(30, max(20, int(height * 0.045))))
        self.small_font = self._font(min(21, max(16, int(height * 0.03))))
        self.sound_enabled = sound_enabled
        son().set_enabled(sound_enabled)
        self.audio_settings = SettingAudio()
        self.language_settings = SettingLanguage()
        self.preferences = general if general is not None else preferences
        self.background_index = background_index % len(
            self.BACKGROUND_PRESETS
        )
        self.active_category = 0
        self.row_index = 0
        self._text_cache: dict[
            tuple[str, int, Color, bool, int], pygame.Surface
        ] = {}
        self._title_cache: dict[
            tuple[str, int, int], pygame.Surface
        ] = {}
        self._panel_cache: dict[tuple[int, int], pygame.Surface] = {}

    def _px(self, base: int, minimum: int = 8) -> int:
        scale = max(0.8, min(1.4, self.screen.get_height() / 756))
        return max(minimum, round(base * scale))

    def _text(
        self,
        text: str,
        size: int,
        color: Color,
        bold: bool = False,
        max_width: int = 0,
        min_size: int = 8,
    ) -> pygame.Surface:
        key = (text, size, color, bold, max_width)
        cached = self._text_cache.get(key)
        if cached is not None:
            return cached
        current = size
        while True:
            font = self._font(current)
            font.set_bold(bold)
            surface = text_renderer().render(font, text, color)
            if (
                not max_width
                or surface.get_width() <= max_width
                or current <= min_size
            ):
                break
            current -= 1
        shown = text
        while max_width and surface.get_width() > max_width and len(shown) > 1:
            shown = shown[:-1]
            surface = text_renderer().render(
                font, shown.rstrip() + "...", color
            )
        if len(self._text_cache) > 600:
            self._text_cache.clear()
        self._text_cache[key] = surface
        return surface

    def _on_off(self, enabled: bool) -> str:
        return localization().translate(
            "settings.on" if enabled else "settings.off"
        ).upper()

    def _theme_name(self) -> str:
        name = self.BACKGROUND_PRESETS[self.background_index][0]
        return localization().translate(f"theme.{name.lower()}")

    def _layout(self) -> Layout:
        width, height = self.screen.get_size()
        margin = max(18, int(width * 0.0245))
        sidebar_width = max(150, min(230, int(width * 0.137)))
        panel_top = int(height * 0.2115)
        card_height = max(44, min(62, int(height * 0.0675)))
        card_gap = max(6, int(height * 0.0132))
        categories = [
            pygame.Rect(
                margin,
                panel_top + index * (card_height + card_gap),
                sidebar_width,
                card_height,
            )
            for index in range(len(self.CATEGORY_KEYS))
        ]

        panel_left = margin + sidebar_width + max(24, int(width * 0.02))
        panel = pygame.Rect(
            panel_left,
            panel_top,
            max(1, width - panel_left - margin),
            max(1, int(height * 0.628)),
        )
        row_height = max(46, min(70, int(panel.height * 0.135)))
        rows = [
            pygame.Rect(
                panel.left + 22,
                panel.top + self.HEADER_HEIGHT + index * row_height,
                max(1, panel.width - 44),
                row_height,
            )
            for index in range(self.GENERAL_ROW_COUNT)
        ]
        return Layout(categories, panel, rows)

    def _footer_buttons(self) -> list[FooterButton]:
        width, height = self.screen.get_size()
        margin = max(18, int(width * 0.0245))
        button_height = max(30, min(40, int(height * 0.046)))
        top = height - self._px(22, 12) - button_height
        specs = (
            ("ESC", "settings.key_back"),
            ("TAB", "settings.key_switch_next"),
            ("CTRL+TAB", "settings.key_switch_prev"),
            ("R", "settings.key_reset"),
            ("ENTER", "settings.key_confirm"),
        )
        panel_right = self._layout().panel.right
        gap = 10
        label_size = self._px(16, 11)
        while True:
            keys = [
                self._text(key, max(9, label_size - 4), self.TEXT, True)
                for key, _ in specs
            ]
            labels: list[pygame.Surface] = []
            for _, label_key in specs:
                try:
                    label_text = localization().translate(label_key)
                except KeyError:
                    label_text = label_key.rsplit(".", 1)[-1].replace("_", " ")
                labels.append(
                    self._text(label_text, label_size, self.TEXT)
                )
            widths = [
                setting_widgets().key_button_width(
                    key, label, button_height
                )
                for key, label in zip(keys, labels)
            ]
            total = sum(widths) + max(0, len(specs) - 1) * gap
            if total <= panel_right - margin or label_size <= 9:
                break
            label_size -= 1

        buttons: list[FooterButton] = []
        x = margin
        left_count = min(3, max(1, (len(specs) + 1) // 2))
        if len(specs) == 1:
            left_count = 1
        for index in range(left_count):
            rect = pygame.Rect(x, top, widths[index], button_height)
            buttons.append(
                FooterButton(rect, keys[index], labels[index])
            )
            x += widths[index] + gap
        right = panel_right
        for index in range(len(specs) - 1, left_count - 1, -1):
            rect = pygame.Rect(0, top, widths[index], button_height)
            rect.right = right
            buttons.append(
                FooterButton(rect, keys[index], labels[index])
            )
            right = rect.left - gap
        return buttons

    def _title_surfaces(
        self,
        max_width: int,
    ) -> pygame.Surface:
        text = localization().translate("settings.title").upper()
        size = self._px(104, 22)
        key = (text, size, max_width)
        cached = self._title_cache.get(key)
        if cached is not None:
            return cached
        while True:
            font = self._font(size)
            main = text_renderer().render(font, text, (225, 166, 36))
            if main.get_width() <= max_width or size <= 22:
                break
            size -= 2
        self._title_cache.clear()
        self._title_cache[key] = main
        return main

    def _draw_title(self, margin: int) -> None:
        main = self._title_surfaces(int(self.screen.get_width() * 0.34))
        y = int(self.screen.get_height() * 0.035)
        self.screen.blit(main, (margin, y))

    def _draw_category(
        self,
        key: str,
        rect: pygame.Rect,
        selected: bool,
    ) -> None:
        if selected:
            setting_widgets().draw_glow(self.screen, rect, 9, 9, 95)
        fill = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(
            fill,
            (92, 44, 14, 255) if selected else (0, 0, 0, 0),
            fill.get_rect(),
        )
        self.screen.blit(fill, rect.topleft)
        pygame.draw.rect(
            self.screen,
            self.ORANGE if selected else (100, 72, 74),
            rect,
            width=2 if selected else 1,
            border_radius=5,
        )

        ball = max(8, min(12, int(rect.height * 0.21)))
        text_width = max(40, rect.width - 14 - (ball * 2 + 38))
        title = self._text(
            localization().translate(key),
            self._px(16, 10),
            self.GOLD if selected else self.WHITE,
            max_width=text_width,
            min_size=9,
        )
        hint = self._text(
            localization().translate(f"{key}_hint"),
            self._px(10, 8),
            self.MUTED,
            max_width=rect.width - 28,
            min_size=5,
        )
        self.screen.blit(title, (rect.left + 14, rect.top + 5))
        self.screen.blit(
            hint,
            (rect.left + 14, rect.bottom - hint.get_height() - 5),
        )
        if selected:
            setting_widgets().draw_pointer(
                self.screen,
                (rect.right + 7, rect.centery),
                7,
                self.ORANGE,
            )

    def _draw_panel(self, panel: pygame.Rect) -> None:
        setting_widgets().draw_glow(self.screen, panel, 14, 12, 75)
        pygame.draw.rect(
            self.screen,
            (92, 44, 14, 228),
            panel,
            width=1,
            border_radius=5,
        )

        key = self.CATEGORY_KEYS[self.active_category]
        heading = self._text(
            localization().translate(key),
            self._px(30, 20),
            self.GOLD,
            max_width=panel.width - 60,
        )
        heading_y = panel.top + max(12, self._px(12, 10))
        self.screen.blit(heading, (panel.left + 22, heading_y))
        pygame.draw.line(
            self.screen,
            (200, 125, 70),
            (panel.left + 20, panel.top + self.HEADER_HEIGHT - 2),
            (panel.right - 20, panel.top + self.HEADER_HEIGHT - 2),
            1,
        )

    def _draw_row_text(
        self,
        row: pygame.Rect,
        title: str,
        hint: str,
        limit: int,
    ) -> None:
        title_surface = self._text(
            title,
            self._px(21, 13),
            self.TEXT,
            max_width=limit,
            min_size=10,
        )
        hint_surface = self._text(
            hint,
            self._px(13, 9),
            self.MUTED,
            max_width=limit,
            min_size=7,
        )
        block = title_surface.get_height() + hint_surface.get_height() + 1
        top = row.centery - block // 2
        self.screen.blit(title_surface, (row.left + 14, top))
        self.screen.blit(
            hint_surface,
            (row.left + 14, top + title_surface.get_height() + 1),
        )

    def _draw_row_separator(self, row: pygame.Rect) -> None:
        pygame.draw.line(
            self.screen,
            (96, 82, 90),
            (row.left, row.bottom),
            (row.right, row.bottom),
            1,
        )

    def _draw_placeholder(self, layout: Layout) -> None:
        row = layout.rows[0]
        key = (
            "settings.graphics_options"
            if self.active_category == 1
            else "settings.controls_options"
        )
        value = self._text(
            localization().translate("settings.coming_soon"),
            self._px(21, 13),
            self.MUTED
        )
        title = self._text(
            localization().translate(key),
            self._px(21, 13),
            self.TEXT,
            max_width=max(40, row.width - value.get_width() - 60),
            min_size=10,
        )
        self.screen.blit(
            title,
            title.get_rect(midleft=(row.left + 14, row.centery)),
        )
        self.screen.blit(
            value,
            value.get_rect(midright=(row.right - 22, row.centery)),
        )
        self._draw_row_separator(row)

    def _draw_footer(self) -> None:
        for button in self._footer_buttons():
            setting_widgets().draw_key_button(
                self.screen,
                button.rect,
                button.key,
                button.label,
                False,
            )

    def draw(self) -> None:
        layout = self._layout()
        self.screen.blit(self._backdrop, (0, 0))
        self._draw_title(layout.categories[0].left)
        for index, (key, rect) in enumerate(
            zip(self.CATEGORY_KEYS, layout.categories)
        ):
            self._draw_category(key, rect, index == self.active_category)
        self._draw_panel(layout.panel)

        if self.active_category == 0:
            self._draw_general(layout)
        elif self.active_category == 2:
            self.audio_settings.draw(
                self.screen,
                layout.panel,
                self.font,
                self.small_font,
                self.TEXT,
                self.GOLD,
                self.MUTED,
            )
        elif self.active_category == 4:
            self.language_settings.draw(
                self.screen,
                layout.panel,
                self.small_font,
                self.TEXT,
                self.MUTED,
            )
        else:
            self._draw_placeholder(layout)
        self._draw_footer()
        pygame.display.flip()

    def _switch_category(self, index: int) -> None:
        self.active_category = index % len(self.CATEGORY_KEYS)
        son().play_scroll()

    def _confirm(self) -> None:
        if self.active_category == 0:
            self._adjust_row(self.row_index, 1)
        elif self.active_category == 2:
            self.audio_settings.toggle_mute()
        elif self.active_category == 4:
            self.language_settings.apply()

    def _reset_defaults(self) -> None:
        if self.active_category == 0:
            self.background_index = 0
            self.preferences.reset()
        elif self.active_category == 2:
            for sound_type in son().SOUND_TYPES:
                son().set_volume(sound_type, son().MAX_VOLUME)
                son().set_muted(sound_type, False)
            audio_store().save(son())
        elif self.active_category == 4:
            language_store().save("en")
            localization().set_language("en")
            codes = [code for code, _ in self.language_settings.languages]
            self.language_settings.selected = codes.index("en")
            pygame.display.set_caption(
                localization().translate("settings.title")
            )
        else:
            return
        son().play_choice()

    def _audio_key(self, key: int) -> None:
        if key == pygame.K_UP:
            self.audio_settings.select(-1)
        elif key == pygame.K_DOWN:
            self.audio_settings.select(1)
        elif key == pygame.K_LEFT:
            self.audio_settings.adjust_volume(-1)
        elif key == pygame.K_RIGHT:
            self.audio_settings.adjust_volume(1)
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._confirm()

    def _language_key(self, key: int) -> None:
        panel = self._layout().panel
        if key == pygame.K_UP:
            self.language_settings.move(-1, panel)
        elif key == pygame.K_DOWN:
            self.language_settings.move(1, panel)
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            self._confirm()

    def _on_key(self, event: pygame.event.Event) -> bool:
        key = event.key
        if key == pygame.K_ESCAPE:
            son().play_choice()
            return True
        if key == pygame.K_TAB:
            step = -1 if event.mod & pygame.KMOD_CTRL else 1
            self._switch_category(self.active_category + step)
        elif key == pygame.K_r:
            self._reset_defaults()
        elif self.active_category == 0:
            self._general_key(key)
        elif self.active_category == 2:
            self._audio_key(key)
        elif self.active_category == 4:
            self._language_key(key)
        elif key == pygame.K_UP:
            self._switch_category(self.active_category - 1)
        elif key == pygame.K_DOWN:
            self._switch_category(self.active_category + 1)
        return False

    def run(self) -> tuple[bool, int] | None:
        pygame.mouse.set_visible(False)
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.mouse.set_visible(True)
                    return None
                if event.type == pygame.KEYDOWN:
                    if self._on_key(event):
                        pygame.mouse.set_visible(True)
                        return self.sound_enabled, self.background_index

            self.draw()
            son().update()
            self.clock.tick(30)
