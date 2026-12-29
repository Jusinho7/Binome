import math
from pathlib import Path

import pygame
from ..base import font_loader
from ..localization import localization, text_renderer
from ..son import son


class PauseMenu:
    OPTIONS = ("resume", "restart", "leaderboard", "settings", "quit")
    ACTIONS = ("resume", "restart", "leaderboard", "setting", "quit")
    GOLD = (255, 202, 92)
    ORANGE = (255, 91, 38)
    TEXT = (235, 230, 220)
    MUTED = (150, 145, 145)

    def __init__(
        self,
        screen: pygame.Surface,
        clock: pygame.time.Clock,
        score: int = 0,
        level: int = 1,
        elapsed_seconds: int = 0,
    ) -> None:
        self.screen = screen
        self.clock = clock
        self.score = score
        self.level = level
        self.elapsed_seconds = max(0, elapsed_seconds)
        self._fonts: dict[int, pygame.font.Font] = {}
        self._panel_background = self._load_panel_background(
            self._panel_rect().size
        )

    def _font(self, size: int) -> pygame.font.Font:
        if size not in self._fonts:
            self._fonts[size] = font_loader().load(size)
        return self._fonts[size]

    def _load_panel_background(
        self,
        size: tuple[int, int],
    ) -> pygame.Surface:
        image_path = (
            Path(__file__).resolve().parents[2]
            / "assets"
            / "Menu_pause_background.png"
        )
        image = pygame.image.load(str(image_path)).convert()
        scale = max(
            size[0] / image.get_width(),
            size[1] / image.get_height(),
        )
        scaled_size = (
            round(image.get_width() * scale),
            round(image.get_height() * scale),
        )
        scaled = pygame.transform.smoothscale(image, scaled_size)
        crop = pygame.Rect(
            (scaled_size[0] - size[0]) // 2,
            (scaled_size[1] - size[1]) // 2,
            *size,
        )
        background = scaled.subsurface(crop).copy()
        shade = pygame.Surface(size, pygame.SRCALPHA)
        shade.fill((3, 5, 9, 100))
        background.blit(shade, (0, 0))
        return background

    def _panel_rect(self) -> pygame.Rect:
        width, height = self.screen.get_size()
        panel_height = min(height - 24, max(280, round(height * 0.93)))
        panel_width = min(
            width - 24,
            max(220, round(panel_height * 0.585)),
        )
        return pygame.Rect(
            (width - panel_width) // 2,
            (height - panel_height) // 2,
            panel_width,
            panel_height,
        )

    def _draw_button(
        self,
        rect: pygame.Rect,
        label: str,
        selected: bool,
    ) -> None:
        if selected:
            border = (218, 171, 58)
            color = (255, 250, 240)
        else:
            border = (83, 82, 81)
            color = self.TEXT

        if selected:
            pygame.draw.rect(
                self.screen,
                (255, 91, 38),
                rect,
                border_radius=5,
            )
        pygame.draw.rect(
            self.screen,
            border,
            rect,
            width=2,
            border_radius=5,
        )

        font_size = max(12, round(rect.height * 0.42))
        font = self._font(font_size)
        text = text_renderer().render(font, label.upper(), color)
        max_width = rect.width - 48
        while text.get_width() > max_width and font_size > 10:
            font_size -= 1
            text = text_renderer().render(
                self._font(font_size),
                label.upper(),
                color,
            )
        self.screen.blit(text, text.get_rect(center=rect.center))

    def _draw_stat_icon(self, kind: str, center: tuple[int, int]) -> None:
        x, y = center
        if kind == "score":
            points: list[tuple[float, float]] = []
            for index in range(10):
                angle = -math.pi / 2 + index * math.pi / 5
                radius = 6 if index % 2 == 0 else 3
                points.append(
                    (
                        round(x + math.cos(angle) * radius),
                        round(y + math.sin(angle) * radius),
                    )
                )
            pygame.draw.polygon(self.screen, self.GOLD, points)
        elif kind == "level":
            pygame.draw.circle(self.screen, self.GOLD, center, 5, 1)
            pygame.draw.circle(self.screen, self.GOLD, center, 1)
        else:
            pygame.draw.circle(self.screen, self.GOLD, center, 5, 1)
            pygame.draw.line(self.screen, self.GOLD, center, (x, y - 3), 1)
            pygame.draw.line(self.screen, self.GOLD, center, (x + 3, y + 2), 1)

    def _draw_stats(self, panel: pygame.Rect, scale: float) -> None:
        box = pygame.Rect(
            panel.left + round(panel.width * 0.09),
            panel.top + round(panel.height * 0.68),
            round(panel.width * 0.82),
            round(panel.height * 0.19),
        )
        stats_background = pygame.Surface(box.size, pygame.SRCALPHA)
        pygame.draw.rect(
            stats_background,
            (0, 0, 0, 165),
            stats_background.get_rect(),
            border_radius=7,
        )
        self.screen.blit(stats_background, box.topleft)

        header_font = self._font(max(9, round(10 * scale)))
        header = text_renderer().render(
            header_font,
            localization().translate("pause.session_stats").upper(),
            self.GOLD,
        )
        self.screen.blit(
            header,
            header.get_rect(
                center=(box.centerx, box.top + round(box.height * 0.19))
            ),
        )

        minutes, seconds = divmod(self.elapsed_seconds, 60)
        values = (
            (
                "score",
                localization().translate("pause.score"),
                f"{self.score:,}",
            ),
            (
                "level",
                localization().translate("pause.level"),
                f"{self.level:02d}",
            ),
            (
                "time",
                localization().translate("pause.time"),
                f"{minutes:02d}:{seconds:02d}",
            ),
        )
        row_height = (box.height - round(box.height * 0.37)) // len(values)
        font = self._font(max(9, round(10 * scale)))
        for index, (kind, label, value) in enumerate(values):
            row_top = box.top + round(box.height * 0.34) + index * row_height
            center_y = row_top + row_height // 2
            if index:
                pygame.draw.line(
                    self.screen,
                    (55, 53, 50),
                    (box.left + 12, row_top),
                    (box.right - 12, row_top),
                    1,
                )
            self._draw_stat_icon(
                kind,
                (box.left + round(17 * scale), center_y),
            )
            label_surface = text_renderer().render(
                font, label.upper(), self.MUTED
            )
            self.screen.blit(
                label_surface,
                label_surface.get_rect(
                    midleft=(box.left + round(30 * scale), center_y)
                ),
            )
            value_surface = text_renderer().render(font, value, self.ORANGE)
            self.screen.blit(
                value_surface,
                value_surface.get_rect(
                    midright=(box.right - round(12 * scale), center_y)
                ),
            )

    def _draw(self, background: pygame.Surface, selected: int) -> None:
        self.screen.blit(background, (0, 0))
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((3, 5, 9, 165))
        self.screen.blit(overlay, (0, 0))

        panel = self._panel_rect()
        self.screen.blit(self._panel_background, panel.topleft)

        scale = min(panel.width / 290, panel.height / 498)
        title_font = self._font(max(24, round(34 * scale)))
        title = text_renderer().render(
            title_font,
            localization().translate("pause.title"),
            self.GOLD,
        )
        self.screen.blit(
            title,
            title.get_rect(
                center=(panel.centerx, panel.top + round(panel.height * 0.18))
            ),
        )
        button_width = round(panel.width * 0.78)
        button_height = max(24, round(panel.height * 0.055))
        button_gap = max(5, round(panel.height * 0.012))
        button_left = panel.centerx - button_width // 2
        buttons_top = panel.top + round(panel.height * 0.28)
        for index, option in enumerate(self.OPTIONS):
            rect = pygame.Rect(
                button_left,
                buttons_top + index * (button_height + button_gap),
                button_width,
                button_height,
            )
            self._draw_button(
                rect,
                localization().translate(f"pause.{option}"),
                index == selected,
            )

        self._draw_stats(panel, scale)
        footer_size = max(7, round(8 * scale))
        footer_font = self._font(footer_size)
        footer = text_renderer().render(
            footer_font,
            localization().translate("pause.footer"),
            self.MUTED,
        )
        footer_width = panel.width - 24
        while footer.get_width() > footer_width and footer_size > 7:
            footer_size -= 1
            footer_font = self._font(footer_size)
            footer = text_renderer().render(
                footer_font,
                localization().translate("pause.footer"),
                self.MUTED,
            )
        self.screen.blit(
            footer,
            footer.get_rect(
                center=(panel.centerx, panel.top + round(panel.height * 0.94))
            ),
        )

    def run(self) -> str:
        width, height = self.screen.get_size()
        scale = (max(1, width // 16), max(1, height // 16))
        background = pygame.transform.smoothscale(
            pygame.transform.smoothscale(self.screen, scale),
            (width, height),
        )
        selected = 0

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type != pygame.KEYDOWN:
                    continue
                if event.key in (pygame.K_UP, pygame.K_w):
                    selected = (selected - 1) % len(self.OPTIONS)
                    son().play_scroll()
                elif event.key in (pygame.K_DOWN, pygame.K_s):
                    selected = (selected + 1) % len(self.OPTIONS)
                    son().play_scroll()
                elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    son().play_choice()
                    return self.ACTIONS[selected]
                elif event.key == pygame.K_ESCAPE:
                    son().play_choice()
                    return "resume"

            self._draw(background, selected)
            pygame.display.flip()
            son().update()
            self.clock.tick(30)
