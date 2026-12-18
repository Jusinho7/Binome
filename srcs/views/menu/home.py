import pygame


class Home:
    BG = (15, 15, 25)
    TITLE = (255, 220, 60)
    TEXT = (200, 200, 220)
    SELECTED = (50, 80, 255)

    def __init__(
        self,
        size: tuple[int, int] = (800, 600),
        screen: pygame.Surface | None = None,
    ) -> None:
        pygame.init()
        self.screen = (
            screen if screen is not None else pygame.display.set_mode(size)
        )
        pygame.display.set_caption("Pac-Man")
        self.clock = pygame.time.Clock()
        self.title_font = pygame.font.Font(None, 96)
        self.font = pygame.font.Font(None, 48)
        self.options = ["Play", "Leaverborad", "Quit"]
        self.index = 0

    def _draw_text(self, text: str, font: pygame.font.Font,
                   color: tuple[int, int, int], y: int) -> None:
        surface = font.render(text, True, color)
        rect = surface.get_rect(center=(self.screen.get_width() // 2, y))
        self.screen.blit(surface, rect)

    def draw(self) -> None:
        self.screen.fill(self.BG)
        h = self.screen.get_height()
        self._draw_text("PAC-MAN", self.title_font, self.TITLE, h // 4)
        for i, option in enumerate(self.options):
            color = self.SELECTED if i == self.index else self.TEXT
            label = f"> {option} <" if i == self.index else option
            self._draw_text(label, self.font, color, h // 2 + i * 70)
        pygame.display.flip()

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
