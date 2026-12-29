from collections.abc import Callable

import pygame

from ..base import font_loader
from ..localization import localization, text_renderer
from ..son import Son, son


class SettingAudio:
    def __init__(
        self,
        on_adjust_volume: Callable[[str, int], bool],
        on_toggle_mute: Callable[[str], None],
        sound: Son | None = None,
    ) -> None:
        self.sound = sound if sound is not None else son()
        self.on_adjust_volume = on_adjust_volume
        self.on_toggle_mute = on_toggle_mute
        self.selected = 0

    def select(self, direction: int) -> None:
        self.selected = (self.selected + direction) % len(
            self.sound.SOUND_TYPES
        )
        self.sound.play_scroll()

    def adjust_volume(self, direction: int) -> None:
        sound_type = self.sound.SOUND_TYPES[self.selected]
        if self.on_adjust_volume(sound_type, direction):
            self.sound.play_choice()

    def toggle_mute(self) -> None:
        sound_type = self.sound.SOUND_TYPES[self.selected]
        self.on_toggle_mute(sound_type)
        self.sound.play_choice()

    def _rows(self, panel: pygame.Rect) -> list[pygame.Rect]:
        top = panel.top + 64
        bottom = panel.bottom - 34
        gap = 8
        height = max(36, min(54, (bottom - top - 2 * gap) // 3))
        return [
            pygame.Rect(
                panel.left + 20,
                top + index * (height + gap),
                panel.width - 40,
                height,
            )
            for index in range(len(self.sound.SOUND_TYPES))
        ]

    def _controls(
        self,
        row: pygame.Rect,
        sound_type: str,
        font: pygame.font.Font,
    ) -> tuple[pygame.Rect, pygame.Rect, pygame.Rect, str, str]:
        level = self.sound.volume(sound_type)
        muted = self.sound.is_muted(sound_type)
        label = localization().translate(f"audio.{sound_type}")
        value = f"{level}/5"
        state = localization().translate(
            "settings.off" if muted else "settings.on"
        )

        padding = 12
        gap = 8
        text_color = (255, 255, 255)
        state_width = max(
            44,
            text_renderer().render(font, state, text_color).get_width() + 16,
        )
        value_width = text_renderer().render(
            font, value, text_color
        ).get_width()
        label_width = text_renderer().render(
            font, label, text_color
        ).get_width()
        bar_width = max(
            28,
            min(
                84,
                row.width
                - 2 * padding
                - label_width
                - value_width
                - state_width
                - 3 * gap,
            ),
        )
        state_rect = pygame.Rect(
            row.right - padding - state_width,
            row.top + 6,
            state_width,
            row.height - 12,
        )
        value_rect = pygame.Rect(
            state_rect.left - gap - value_width,
            row.top,
            value_width,
            row.height,
        )
        bar_rect = pygame.Rect(
            value_rect.left - gap - bar_width,
            row.centery - 7,
            bar_width,
            14,
        )
        return bar_rect, value_rect, state_rect, label, value

    def draw(
        self,
        screen: pygame.Surface,
        panel: pygame.Rect,
        font: pygame.font.Font,
        small_font: pygame.font.Font,
        text_color: tuple[int, int, int],
        accent: tuple[int, int, int],
        muted_color: tuple[int, int, int],
    ) -> None:
        rows = self._rows(panel)
        for index, (sound_type, row) in enumerate(
            zip(self.sound.SOUND_TYPES, rows)
        ):
            selected = index == self.selected
            if selected:
                highlight = pygame.Surface(row.size, pygame.SRCALPHA)
                highlight.fill((*accent, 28))
                screen.blit(highlight, row.topleft)
                pygame.draw.line(
                    screen,
                    accent,
                    row.topleft,
                    (row.left, row.bottom),
                    3,
                )
            if index < len(rows) - 1:
                pygame.draw.line(
                    screen,
                    (115, 100, 120),
                    (row.left, row.bottom),
                    (row.right, row.bottom),
                    1,
                )
            bar, value_rect, state_rect, label, value = self._controls(
                row,
                sound_type,
                small_font,
            )
            label_surface = text_renderer().render(
                small_font, label, text_color
            )
            screen.blit(
                label_surface,
                label_surface.get_rect(
                    midleft=(row.left + 12, row.centery)
                ),
            )

            level = self.sound.volume(sound_type)
            segment_gap = 3
            segment_width = max(
                1,
                (bar.width - segment_gap * (self.sound.MAX_VOLUME - 1))
                // self.sound.MAX_VOLUME,
            )
            for segment in range(self.sound.MAX_VOLUME):
                segment_rect = pygame.Rect(
                    bar.left + segment * (segment_width + segment_gap),
                    bar.top,
                    segment_width,
                    bar.height,
                )
                pygame.draw.rect(
                    screen,
                    accent if segment < level else (72, 62, 70),
                    segment_rect,
                    border_radius=3,
                )

            value_surface = text_renderer().render(
                small_font, value, text_color
            )
            screen.blit(
                value_surface,
                value_surface.get_rect(center=value_rect.center),
            )
            muted = self.sound.is_muted(sound_type)
            state_color = muted_color if muted else accent
            pygame.draw.rect(
                screen,
                (45, 28, 38) if muted else (25, 45, 36),
                state_rect,
                border_radius=6,
            )
            pygame.draw.rect(
                screen,
                state_color,
                state_rect,
                width=1,
                border_radius=6,
            )
            state_surface = text_renderer().render(
                small_font,
                localization().translate(
                    "settings.off" if muted else "settings.on"
                ),
                state_color,
            )
            screen.blit(
                state_surface,
                state_surface.get_rect(center=state_rect.center),
            )

        help_size = max(10, small_font.get_height() - 8)
        help_font = font_loader().load(help_size)
        help_text = text_renderer().render(
            help_font,
            localization().translate("audio.help"),
            muted_color,
        )
        help_width = panel.width - 28
        while help_text.get_width() > help_width and help_size > 10:
            help_size -= 1
            help_font = font_loader().load(help_size)
            help_text = text_renderer().render(
                help_font,
                localization().translate("audio.help"),
                muted_color,
            )
        screen.set_clip(
            pygame.Rect(
                panel.left + 14,
                panel.bottom - 28,
                panel.width - 28,
                22,
            )
        )
        screen.blit(
            help_text,
            help_text.get_rect(
                center=(panel.centerx, panel.bottom - 17)
            ),
        )
        screen.set_clip(None)

    def handle_click(
        self,
        position: tuple[int, int],
        panel: pygame.Rect,
        small_font: pygame.font.Font,
    ) -> bool:
        for index, (sound_type, row) in enumerate(
            zip(self.sound.SOUND_TYPES, self._rows(panel))
        ):
            if not row.collidepoint(position):
                continue
            if self.selected != index:
                self.selected = index
                self.sound.play_scroll()
            bar, _, state, _, _ = self._controls(
                row,
                sound_type,
                small_font,
            )
            if state.collidepoint(position):
                self.toggle_mute()
            elif bar.collidepoint(position):
                level = int(
                    (position[0] - bar.left)
                    * self.sound.MAX_VOLUME
                    / bar.width
                ) + 1
                current = self.sound.volume(sound_type)
                updated = max(1, min(self.sound.MAX_VOLUME, level))
                if updated != current:
                    if self.on_adjust_volume(
                        sound_type,
                        updated - current,
                    ):
                        self.sound.play_choice()
            return True
        return False
