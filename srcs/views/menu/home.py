from pathlib import Path

import pygame

from ..base import BaseView


class Home(BaseView):
    SELECTED = (50, 80, 255)

    def __init__(
        self,
        size: tuple[int, int] = (800, 600),
        screen: pygame.Surface | None = None,
    ) -> None:
        super().__init__(size=size, screen=screen)
        self.background = self._load_background()
        self.background_overlay = pygame.Surface(
            self.screen.get_size(),
            pygame.SRCALPHA,
        )
        self.background_overlay.fill((0, 0, 0, 110))
        height = self.screen.get_height()
        self.title_font = pygame.font.Font(
            None,
            min(100, max(48, int(height * 0.14))),
        )
        self.font = pygame.font.Font(
            None,
            min(30, max(16, int(height * 0.045))),
        )
        self.subtitle_font = pygame.font.Font(
            None,
            min(20, max(12, int(height * 0.028))),
        )
        self.options = ["Play", "Leaderboard", "Setting", "Quit"]
        self.subtitles = (
            "START THE GAME",
            "HIGH SCORES",
            "SOUND & BACKGROUND",
            "EXIT TO DESKTOP",
        )
        self.index = 0

    def _load_background(self) -> pygame.Surface:
        asset_path = (
            Path(__file__).resolve().parents[2]
            / "assets"
            / "menu_background.png"
        )
        image = pygame.image.load(str(asset_path)).convert()
        screen_width, screen_height = self.screen.get_size()
        scale = max(
            screen_width / image.get_width(),
            screen_height / image.get_height(),
        )
        scaled_size = (
            round(image.get_width() * scale),
            round(image.get_height() * scale),
        )
        scaled = pygame.transform.smoothscale(image, scaled_size)
        crop = pygame.Rect(
            (scaled_size[0] - screen_width) // 2,
            (scaled_size[1] - screen_height) // 2,
            screen_width,
            screen_height,
        )
        return scaled.subsurface(crop).copy()

    def draw(self) -> None:
        self.screen.blit(self.background, (0, 0))
        self.screen.blit(self.background_overlay, (0, 0))
        width, height = self.screen.get_size()
        margin = max(18, int(width * 0.08))
        title = self.title_font.render("PAC-MAN", True, self.TITLE)
        self.screen.blit(title, (margin, int(height * 0.12)))

        for i, (option, subtitle, rect) in enumerate(
            zip(self.options, self.subtitles, self._option_rects())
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

            label = self.font.render(option.upper(), True, accent)
            self.screen.blit(label, (rect.left + 48, rect.top + 8))
            detail = self.subtitle_font.render(
                subtitle,
                True,
                (220, 205, 180) if selected else (190, 190, 195),
            )
            self.screen.blit(detail, (rect.left + 48, rect.top + 32))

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
        pygame.display.flip()

    def _option_rects(self) -> list[pygame.Rect]:
        width, height = self.screen.get_size()
        margin = max(18, int(width * 0.08))
        row_width = min(520, int(width * 0.82), width - 2 * margin)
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
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self._stop()
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        self._stop()
                        return "quit"
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.index = (self.index - 1) % len(self.options)
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.index = (self.index + 1) % len(self.options)
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        choice = self.options[self.index].lower()
                        if choice == "quit":
                            self._stop()
                        return choice
            self.draw()
            self.clock.tick(30)
        self._stop()
        return ""

    def _stop(self) -> None:
        pygame.quit()


def main() -> None:
    choice = Home().run()
    print(f"Choix : {choice}")


if __name__ == "__main__":
    main()
