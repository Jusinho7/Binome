import pygame

from ..base import BaseView
from ..localization import localization, text_renderer
from ..son import son
from ...repositories.scores import score_repository


class Home(BaseView):
    SELECTED = (50, 80, 255)

    def __init__(
        self,
        size: tuple[int, int] = (800, 600),
        screen: pygame.Surface | None = None,
        highscore_filename: str = "highscores.json",
    ) -> None:
        super().__init__(size=size, screen=screen)
        self.background = self._load_background("home_background.png")
        self.background_overlay = self._background_overlay(110)
        height = self.screen.get_height()
        subtitle_size = min(18, max(15, int(height * 0.03)))
        self.title_font = self._font(min(100, max(48, int(height * 0.14))))
        self.font = self._font(min(36, max(18, int(height * 0.052))))
        self.subtitle_font = self._font(subtitle_size)
        self.score_font = self._font(subtitle_size)
        self.options = ["Play", "Leaderboard", "Setting", "Quit"]
        self.option_keys = (
            "play",
            "leaderboard",
            "settings",
            "quit",
        )
        self.top_scores = score_repository().load_scores(
            highscore_filename,
            limit=4,
        )
        self.index = 0

    def draw(self) -> None:
        self.screen.blit(self.background, (0, 0))
        self.screen.blit(self.background_overlay, (0, 0))
        width, height = self.screen.get_size()
        margin = max(18, int(width * 0.08))
        title = self.title_font.render("PAC-MAN", True, self.TITLE)
        self.screen.blit(title, (margin, int(height * 0.12)))

        for i, (option, option_key, rect) in enumerate(
            zip(self.options, self.option_keys, self._option_rects())
        ):
            selected = i == self.index
            if selected:
                button = pygame.Surface(rect.size, pygame.SRCALPHA)
                button.fill((14, 17, 26, 190))
                self.screen.blit(button, rect.topleft)
                pygame.draw.rect(
                    self.screen,
                    (255, 170, 75),
                    rect,
                    width=2,
                    border_radius=5,
                )

            accent = (255, 190, 110) if selected else self.TEXT
            self._draw_icon(option, (rect.left + 25, rect.centery), accent)

            label = text_renderer().render(
                self.font,
                localization().translate(f"menu.{option_key}").upper(),
                accent,
            )
            detail = text_renderer().render(
                self.subtitle_font,
                localization().translate(f"menu.subtitle.{option_key}"),
                (220, 205, 180) if selected else (190, 190, 195),
            )
            text_gap = 0
            text_height = label.get_height() + detail.get_height() + text_gap
            text_top = rect.centery - text_height // 2
            label_rect = label.get_rect(
                topleft=(rect.left + 48, text_top)
            )
            detail_rect = detail.get_rect(
                topleft=(
                    rect.left + 48,
                    label_rect.bottom + text_gap,
                )
            )
            self.screen.blit(label, label_rect)
            self.screen.blit(detail, detail_rect)

            if selected:
                pygame.draw.lines(
                    self.screen,
                    accent,
                    False,
                    (
                        (rect.right - 18, rect.centery - 6),
                        (rect.right - 12, rect.centery),
                        (rect.right - 18, rect.centery + 6),
                    ),
                    2,
                )
        self._draw_top_scores()
        pygame.display.flip()

    def _draw_top_scores(self) -> None:
        width, height = self.screen.get_size()
        margin = max(18, int(width * 0.08))
        menu_right = margin + self._option_rects()[0].width
        panel_left = max(int(width * 0.56), menu_right + 24)
        panel_width = width - panel_left - margin
        if panel_width < 1:
            return

        panel = pygame.Rect(
            panel_left,
            int(height * 0.25),
            panel_width,
            int(height * 0.5),
        )
        panel_surface = pygame.Surface(panel.size, pygame.SRCALPHA)
        panel_surface.fill((8, 12, 24, 155))
        self.screen.blit(panel_surface, panel.topleft)

        heading_font = self._font(min(42, max(24, int(height * 0.06))))
        heading = text_renderer().render(
            heading_font,
            localization().translate("menu.top_scores"),
            self.TITLE,
        )
        self.screen.blit(
            heading,
            heading.get_rect(
                center=(panel.centerx, panel.top + int(height * 0.055))
            ),
        )

        row_height = max(38, min(58, int(height * 0.065)))
        rows_top = panel.top + int(height * 0.12)
        for rank, (name, score) in enumerate(self.top_scores, 1):
            color = self.RANK_COLORS[
                min(rank - 1, len(self.RANK_COLORS) - 1)
            ]
            row = pygame.Rect(
                panel.left + 12,
                rows_top + (rank - 1) * (row_height + 8),
                panel.width - 24,
                row_height,
            )
            pygame.draw.rect(
                self.screen,
                color,
                row,
                width=1,
                border_radius=8,
            )
            rank_label = self.score_font.render(
                str(rank),
                True,
                color,
            )
            self.screen.blit(
                rank_label,
                rank_label.get_rect(
                    center=(row.left + 22, row.centery)
                ),
            )

            name_label = text_renderer().render(
                self.score_font,
                name.upper(),
                self.TEXT,
            )
            self.screen.blit(
                name_label,
                name_label.get_rect(
                    midleft=(row.left + 42, row.centery)
                ),
            )
            score_label = self.score_font.render(
                score,
                True,
                color,
            )
            self.screen.blit(
                score_label,
                score_label.get_rect(
                    midright=(row.right - 10, row.centery)
                ),
            )

        if not self.top_scores:
            empty = text_renderer().render(
                self.subtitle_font,
                localization().translate("common.no_scores"),
                self.TEXT,
            )
            self.screen.blit(
                empty,
                empty.get_rect(center=(panel.centerx, panel.centery)),
            )

    def _option_rects(self) -> list[pygame.Rect]:
        width, height = self.screen.get_size()
        margin = max(18, int(width * 0.08))
        row_width = min(520, int(width * 0.48), width - 2 * margin)
        row_height = max(48, min(76, int(height * 0.105)))
        gap = max(5, int(height * 0.018))
        start_y = int(height * 0.32)
        return [
            pygame.Rect(
                margin,
                start_y + i * (row_height + gap),
                row_width,
                row_height,
            )
            for i in range(len(self.options))
        ]

    def _draw_icon(
        self,
        option: str,
        center: tuple[int, int],
        color: tuple[int, int, int],
    ) -> None:
        x, y = center
        if option == "Play":
            pygame.draw.circle(self.screen, color, center, 11, 2)
            pygame.draw.polygon(
                self.screen,
                color,
                ((x - 3, y - 6), (x + 5, y), (x - 3, y + 6)),
            )
        elif option == "Leaderboard":
            pygame.draw.line(
                self.screen,
                color,
                (x - 9, y + 9),
                (x + 9, y + 9),
                2,
            )
            for offset, bar_height in ((-6, 7), (0, 13), (6, 10)):
                pygame.draw.rect(
                    self.screen,
                    color,
                    pygame.Rect(
                        x + offset - 2,
                        y + 8 - bar_height,
                        4,
                        bar_height,
                    ),
                )
        elif option == "Setting":
            pygame.draw.circle(self.screen, color, center, 9, 2)
            pygame.draw.circle(self.screen, color, center, 3)
            for dx, dy in ((0, -13), (0, 13), (-13, 0), (13, 0)):
                pygame.draw.line(
                    self.screen,
                    color,
                    (x + dx // 2, y + dy // 2),
                    (x + dx, y + dy),
                    2,
                )
        else:
            pygame.draw.circle(self.screen, color, center, 9, 2)
            pygame.draw.line(self.screen, color, (x, y - 13), (x, y - 1), 2)

    def run(self) -> str:
        pygame.mouse.set_visible(False)
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self._stop()
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.index = (self.index - 1) % len(self.options)
                        son().play_scroll()
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.index = (self.index + 1) % len(self.options)
                        son().play_scroll()
                    elif event.key == pygame.K_RETURN:
                        son().play_choice()
                        choice = self.options[self.index].lower()
                        if choice == "quit":
                            self._stop()
                        return choice
            self.draw()
            son().update()
            self.clock.tick(30)
        self._stop()
        return ""

    def _stop(self) -> None:
        son().stop()
        pygame.quit()

    @classmethod
    def main(cls) -> None:
        choice = cls().run()
        print(f"Choix : {choice}")


if __name__ == "__main__":
    Home.main()
