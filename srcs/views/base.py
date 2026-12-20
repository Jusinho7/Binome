import pygame


class BaseView:
    BG = (15, 15, 25)
    TITLE = (255, 220, 60)
    TEXT = (200, 200, 220)

    def __init__(
        self,
        size: tuple[int, int] = (800, 600),
        screen: pygame.Surface | None = None,
        sreen: pygame.Surface | None = None,
        caption: str = "Pac-Man",
    ) -> None:
        pygame.init()
        if screen is None:
            screen = sreen
        self.screen = (
            screen if screen is not None else pygame.display.set_mode(size)
        )
        pygame.display.set_caption(caption)
        self.clock = pygame.time.Clock()

    def _draw_text(
        self,
        text: str,
        font: pygame.font.Font,
        color: tuple[int, int, int],
        y: int,
    ) -> None:
        surface = font.render(text, True, color)
        rect = surface.get_rect(center=(self.screen.get_width() // 2, y))
        self.screen.blit(surface, rect)
