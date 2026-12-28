import pygame

from ..base import BaseView
from ..localization import localization, text_renderer
from ..son import son
from ...repositories.scores import score_repository


class Leaderboard(BaseView):
    EMPTY = (140, 140, 160)

    def __init__(
        self,
        size: tuple[int, int] = (800, 600),
        screen: pygame.Surface | None = None,
        sreen: pygame.Surface | None = None,
        filename: str = "highscores.json",
    ) -> None:
        super().__init__(
            size=size,
            screen=screen,
            sreen=sreen,
            caption=localization().translate("leaderboard.title"),
        )
        self.background = self._load_background(
            "leaderboard_background.png"
        )
        self.background_overlay = self._background_overlay(110)
        height = self.screen.get_height()
        self.title_font = self._font(min(60, max(50, int(height * 0.075))))
        self.font = self._font(min(25, max(15, int(height * 0.05))))
        self.score_font = self._font(min(25, max(18, int(height * 0.055))))
        self.small_font = self._font(min(20, max(16, int(height * 0.028))))
        self.filename = filename
        self.scores = score_repository().load_scores(self.filename)
        self.scroll = 0

    def _layout(self) -> tuple[pygame.Rect, list[pygame.Rect], int]:
        width, height = self.screen.get_size()
        panel_left = int(width * 0.34)
        panel_right_margin = max(20, int(width * 0.04))
        panel = pygame.Rect(
            panel_left,
            0,
            width - panel_left - panel_right_margin,
            height,
        )
        row_height = max(54, min(88, int(height * 0.095)))
        row_gap = max(8, int(height * 0.018))
        rows_top = int(height * 0.26)
        footer_y = height - max(28, int(height * 0.06))
        available_height = max(row_height, footer_y - rows_top - 16)
        visible_count = max(
            1,
            (available_height + row_gap) // (row_height + row_gap),
        )
        visible_scores = self.scores[
            self.scroll:self.scroll + visible_count
        ]
        row_width = panel.width - 36
        rows: list[pygame.Rect] = []
        for index in range(len(visible_scores)):
            rows.append(
                pygame.Rect(
                    panel.centerx - row_width // 2,
                    rows_top + index * (row_height + row_gap),
                    row_width,
                    row_height,
                )
            )
        return panel, rows, footer_y

    def draw(self) -> None:
        self.screen.blit(self.background, (0, 0))
        self.screen.blit(self.background_overlay, (0, 0))
        panel, rows, footer_y = self._layout()
        title = text_renderer().render(
            self.title_font,
            localization().translate("leaderboard.title").upper(),
            self.TITLE,
        )
        title_y = int(self.screen.get_height() * 0.14)
        self.screen.blit(
            title,
            title.get_rect(center=(panel.centerx, title_y)),
        )
        pygame.draw.line(
            self.screen,
            (255, 170, 65),
            (panel.left + 18, int(self.screen.get_height() * 0.205)),
            (panel.right - 18, int(self.screen.get_height() * 0.205)),
            2,
        )

        if self.scores:
            visible_scores = self.scores[
                self.scroll:self.scroll + len(rows)
            ]
            for rank, ((name, points), row) in enumerate(
                zip(visible_scores, rows),
                self.scroll + 1,
            ):
                color = self.RANK_COLORS[
                    min(rank - 1, len(self.RANK_COLORS) - 1)
                ]
                row_surface = pygame.Surface(row.size, pygame.SRCALPHA)
                row_surface.fill((8, 12, 24, 205))
                self.screen.blit(row_surface, row.topleft)
                pygame.draw.rect(
                    self.screen,
                    color,
                    row,
                    width=2,
                    border_radius=10,
                )

                rank_slot = max(36, self.font.size(str(rank))[0] + 18)
                radius = 0
                badge_center = (row.left + 18 + rank_slot // 2, row.centery)
                pygame.draw.circle(
                    self.screen,
                    color,
                    badge_center,
                    radius,
                    width=2,
                )
                rank_label = self.font.render(str(rank), True, color)
                self.screen.blit(
                    rank_label,
                    rank_label.get_rect(center=badge_center),
                )

                name_label = text_renderer().render(
                    self.font,
                    name.upper(),
                    self.TEXT,
                )
                name_x = row.left + 18 + rank_slot + 18
                score_label = self.score_font.render(
                    points,
                    True,
                    color,
                )
                score_rect = score_label.get_rect(
                    midright=(row.right - 20, row.centery)
                )
                name_area = pygame.Rect(
                    name_x,
                    row.top,
                    max(0, score_rect.left - name_x - 14),
                    row.height,
                )
                name_rect = name_label.get_rect(
                    midleft=(name_x, row.centery)
                )
                self.screen.set_clip(name_area)
                self.screen.blit(name_label, name_rect)
                self.screen.set_clip(None)
                self.screen.blit(score_label, score_rect)
        else:
            message = text_renderer().render(
                self.font,
                localization().translate("common.no_scores"),
                self.EMPTY,
            )
            message_center = (panel.centerx, panel.height // 2)
            self.screen.blit(
                message,
                message.get_rect(center=message_center),
            )

        footer = text_renderer().render(
            self.small_font,
            localization().translate("leaderboard.footer"),
            self.TEXT,
        )
        self.screen.blit(
            footer,
            footer.get_rect(center=(panel.centerx, footer_y)),
        )
        pygame.display.flip()

    def run(self) -> str:
        pygame.mouse.set_visible(False)
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        son().play_choice()
                        running = False
                    elif event.key == pygame.K_DOWN:
                        _, rows, _ = self._layout()
                        new_scroll = min(
                            self.scroll + 1,
                            max(0, len(self.scores) - len(rows)),
                        )
                        if new_scroll != self.scroll:
                            son().play_scroll()
                        self.scroll = new_scroll
                    elif event.key == pygame.K_UP:
                        new_scroll = max(0, self.scroll - 1)
                        if new_scroll != self.scroll:
                            son().play_scroll()
                        self.scroll = new_scroll
            self.draw()
            son().update()
            self.clock.tick(30)
        return "menu"
