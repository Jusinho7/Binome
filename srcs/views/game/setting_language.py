import math

import pygame

from ..base import font_loader
from ..localization import localization, text_renderer
from ..son import son
from ...repositories.save_language import language_store


class SettingLanguage:
    CURRENT = (80, 220, 160)
    SELECTED = (255, 190, 60)

    def __init__(self) -> None:
        self.languages = localization().available_languages()
        codes = [code for code, _ in self.languages]
        self.selected = codes.index(localization().current_language())
        self.scroll_offset = 0

    def _layout(
        self,
        panel: pygame.Rect,
    ) -> tuple[pygame.Rect, pygame.Rect, int, int]:
        area = pygame.Rect(
            panel.left + 20,
            panel.top + 68,
            panel.width - 42,
            panel.height - 84,
        )
        gap = 4
        row_height = max(28, min(38, (area.height - 16) // 5))
        visible = max(1, (area.height + gap) // (row_height + gap))
        track = pygame.Rect(area.right + 5, area.top, 5, area.height)
        return area, track, row_height, visible

    def _clamp_scroll(self, visible: int) -> None:
        self.scroll_offset = max(
            0,
            min(self.scroll_offset, len(self.languages) - visible),
        )

    def _keep_selection_visible(self, visible: int) -> None:
        if self.selected < self.scroll_offset:
            self.scroll_offset = self.selected
        elif self.selected >= self.scroll_offset + visible:
            self.scroll_offset = self.selected - visible + 1
        self._clamp_scroll(visible)

    def move(self, direction: int, panel: pygame.Rect) -> None:
        self.selected = (self.selected + direction) % len(self.languages)
        _, _, _, visible = self._layout(panel)
        self._keep_selection_visible(visible)
        son().play_scroll()

    def scroll(self, direction: int, panel: pygame.Rect) -> None:
        _, _, _, visible = self._layout(panel)
        self.scroll_offset += direction
        self._clamp_scroll(visible)
        if self.selected < self.scroll_offset:
            self.selected = self.scroll_offset
        elif self.selected >= self.scroll_offset + visible:
            self.selected = self.scroll_offset + visible - 1
        son().play_scroll()

    def apply(self) -> None:
        code, _ = self.languages[self.selected]
        language_store().save(code)
        localization().set_language(code)
        pygame.display.set_caption(
            localization().translate("settings.title")
        )
        son().play_choice()

    @staticmethod
    def _draw_star(
        surface: pygame.Surface,
        center: tuple[int, int],
        radius: int,
        color: tuple[int, int, int],
    ) -> None:
        points: list[tuple[int, int]] = []
        for index in range(10):
            point_radius = radius if index % 2 == 0 else radius * 0.45
            angle = -math.pi / 2 + index * math.pi / 5
            points.append(
                (
                    center[0] + int(point_radius * math.cos(angle)),
                    center[1] + int(point_radius * math.sin(angle)),
                )
            )
        pygame.draw.polygon(surface, color, points)

    def _draw_flag(
        self,
        screen: pygame.Surface,
        code: str,
        rect: pygame.Rect,
    ) -> None:
        white = (245, 245, 245)
        red = (210, 20, 45)
        blue = (0, 51, 153)
        green = (0, 130, 75)
        gold = (255, 205, 0)
        screen.fill(white, rect)

        if code == "en":
            screen.fill((20, 40, 100), rect)
            pygame.draw.polygon(
                screen,
                white,
                [
                    rect.topleft,
                    (rect.left + 4, rect.top),
                    rect.bottomright,
                    (rect.right - 4, rect.bottom),
                ],
            )
            pygame.draw.polygon(
                screen,
                white,
                [
                    (rect.right - 4, rect.top),
                    rect.topright,
                    (rect.left + 4, rect.bottom),
                    rect.bottomleft,
                ],
            )
            pygame.draw.rect(
                screen,
                red,
                (rect.left, rect.centery - 2, rect.width, 4),
            )
            pygame.draw.rect(
                screen,
                red,
                (rect.centerx - 3, rect.top, 6, rect.height),
            )
        elif code in ("fr", "it"):
            colors = (blue, white, red) if code == "fr" else (
                green,
                white,
                red,
            )
            for index, color in enumerate(colors):
                stripe = pygame.Rect(
                    rect.left + index * rect.width // 3,
                    rect.top,
                    rect.width // 3 + 1,
                    rect.height,
                )
                pygame.draw.rect(screen, color, stripe)
        elif code in ("es", "ru", "de", "pl"):
            stripes: tuple[tuple[tuple[int, int, int], int], ...]
            if code == "es":
                stripes = ((red, 2), (gold, 4), (red, 2))
            elif code == "ru":
                stripes = ((white, 1), ((40, 90, 200), 1), (red, 1))
            elif code == "de":
                stripes = (((20, 20, 20), 1), (red, 1), (gold, 1))
            else:
                stripes = ((white, 1), (red, 1))
            total = sum(weight for _, weight in stripes)
            y = rect.top
            for color, weight in stripes:
                height = rect.height * weight // total
                pygame.draw.rect(
                    screen,
                    color,
                    (rect.left, y, rect.width, height + 1),
                )
                y += height
        elif code == "pt":
            pygame.draw.rect(
                screen,
                green,
                (rect.left, rect.top, rect.width // 2, rect.height),
            )
            pygame.draw.rect(
                screen,
                red,
                (
                    rect.left + rect.width // 2,
                    rect.top,
                    rect.width - rect.width // 2,
                    rect.height,
                ),
            )
            pygame.draw.circle(
                screen,
                gold,
                rect.center,
                max(3, rect.height // 4),
            )
        elif code == "pt_BR":
            screen.fill((0, 140, 70), rect)
            pygame.draw.polygon(
                screen,
                gold,
                [
                    (rect.centerx, rect.top + 2),
                    (rect.right - 3, rect.centery),
                    (rect.centerx, rect.bottom - 2),
                    (rect.left + 3, rect.centery),
                ],
            )
            pygame.draw.circle(
                screen,
                (30, 60, 150),
                rect.center,
                max(3, rect.height // 4),
            )
        elif code == "mg":
            pygame.draw.rect(
                screen,
                red,
                (
                    rect.left + rect.width // 3,
                    rect.top,
                    rect.width - rect.width // 3,
                    rect.height // 2,
                ),
            )
            pygame.draw.rect(
                screen,
                green,
                (
                    rect.left + rect.width // 3,
                    rect.top + rect.height // 2,
                    rect.width - rect.width // 3,
                    rect.height - rect.height // 2,
                ),
            )
        elif code == "zh":
            screen.fill(red, rect)
            self._draw_star(
                screen,
                (rect.left + rect.width // 4, rect.top + rect.height // 3),
                max(3, rect.height // 4),
                gold,
            )
        elif code == "ar":
            screen.fill((0, 110, 75), rect)
            pygame.draw.circle(
                screen,
                white,
                rect.center,
                rect.height // 4,
                2,
            )
            pygame.draw.line(
                screen,
                white,
                (rect.left + 8, rect.centery + 4),
                (rect.right - 6, rect.centery + 4),
                2,
            )
        elif code == "ja":
            pygame.draw.circle(
                screen,
                red,
                rect.center,
                max(3, rect.height // 3),
            )
        elif code == "ko":
            pygame.draw.circle(
                screen,
                red,
                (rect.centerx, rect.centery - 2),
                max(3, rect.height // 4),
            )
            pygame.draw.circle(
                screen,
                blue,
                (rect.centerx, rect.centery + 2),
                max(3, rect.height // 4),
            )
        elif code == "tr":
            screen.fill(red, rect)
            pygame.draw.circle(
                screen,
                white,
                (rect.centerx - 3, rect.centery),
                max(4, rect.height // 3),
            )
            pygame.draw.circle(
                screen,
                red,
                (rect.centerx - 1, rect.centery - 1),
                max(3, rect.height // 4),
            )
            self._draw_star(
                screen,
                (rect.centerx + rect.width // 4, rect.centery),
                max(2, rect.height // 6),
                white,
            )
        else:
            screen.fill(blue, rect)
        pygame.draw.rect(screen, (175, 165, 175), rect, 1)

    def draw(
        self,
        screen: pygame.Surface,
        panel: pygame.Rect,
        font: pygame.font.Font,
        text_color: tuple[int, int, int],
        muted_color: tuple[int, int, int],
    ) -> None:
        area, track, row_height, visible = self._layout(panel)
        self._clamp_scroll(visible)
        gap = 4

        for offset in range(visible):
            index = self.scroll_offset + offset
            if index >= len(self.languages):
                break
            row = pygame.Rect(
                area.left,
                area.top + offset * (row_height + gap),
                area.width,
                row_height,
            )
            code, name = self.languages[index]
            is_current = code == localization().current_language()
            is_selected = index == self.selected
            pygame.draw.rect(
                screen,
                (38, 32, 48) if is_selected else (18, 22, 42),
                row,
                border_radius=6,
            )
            border = self.CURRENT if is_current else (
                self.SELECTED if is_selected else (100, 75, 100)
            )
            pygame.draw.rect(
                screen,
                border,
                row,
                width=2 if is_current or is_selected else 1,
                border_radius=6,
            )
            if is_current and is_selected:
                pygame.draw.rect(
                    screen,
                    self.SELECTED,
                    row.inflate(-5, -5),
                    width=1,
                    border_radius=4,
                )

            flag = pygame.Rect(row.left + 10, row.centery - 10, 30, 20)
            self._draw_flag(screen, code, flag)
            name_font = font
            name_width = row.right - flag.right - 20
            name_surface = text_renderer().render(
                name_font, name, text_color
            )
            while (
                name_surface.get_width() > name_width
                and name_font.get_height() > 12
            ):
                name_font = font_loader.load(name_font.get_height() - 1)
                name_surface = text_renderer().render(
                    name_font, name, text_color
                )
            screen.blit(
                name_surface,
                name_surface.get_rect(
                    midleft=(flag.right + 12, row.centery)
                ),
            )

        if len(self.languages) > visible:
            pygame.draw.rect(screen, (55, 45, 70), track, border_radius=3)
            thumb_height = max(
                16,
                track.height * visible // len(self.languages),
            )
            max_offset = len(self.languages) - visible
            thumb_top = track.top + (
                (track.height - thumb_height)
                * self.scroll_offset
                // max_offset
            )
            pygame.draw.rect(
                screen,
                muted_color,
                (track.left, thumb_top, track.width, thumb_height),
                border_radius=3,
            )

    def handle_click(
        self,
        position: tuple[int, int],
        panel: pygame.Rect,
    ) -> bool:
        area, track, row_height, visible = self._layout(panel)
        self._clamp_scroll(visible)
        for offset in range(visible):
            index = self.scroll_offset + offset
            if index >= len(self.languages):
                break
            row = pygame.Rect(
                area.left,
                area.top + offset * (row_height + 4),
                area.width,
                row_height,
            )
            if row.collidepoint(position):
                if self.selected != index:
                    self.selected = index
                    son().play_scroll()
                return True

        if track.collidepoint(position) and len(self.languages) > visible:
            max_offset = len(self.languages) - visible
            self.scroll_offset = round(
                (position[1] - track.top)
                * max_offset
                / max(1, track.height)
            )
            self._clamp_scroll(visible)
            if self.selected < self.scroll_offset:
                self.selected = self.scroll_offset
            elif self.selected >= self.scroll_offset + visible:
                self.selected = self.scroll_offset + visible - 1
            son().play_scroll()
            return True
        return False

    def handle_scroll(
        self,
        position: tuple[int, int],
        direction: int,
        panel: pygame.Rect,
    ) -> bool:
        area, _, _, _ = self._layout(panel)
        if not area.collidepoint(position):
            return False
        self.scroll(-direction, panel)
        return True
