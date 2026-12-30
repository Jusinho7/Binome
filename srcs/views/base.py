from pathlib import Path
from functools import lru_cache
import pygame


class FontLoader:
    def __init__(self) -> None:
        self.path = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / "Orbitron[wght].ttf"
        )

    def load(self, size: int) -> pygame.font.Font:
        return pygame.font.Font(str(self.path), size)


@lru_cache(maxsize=1)
def font_loader() -> FontLoader:
    return FontLoader()


class BaseView:
    BG = (15, 15, 25)
    TITLE = (255, 220, 60)
    TEXT = (200, 200, 220)
    RANK_COLORS = (
        (255, 190, 65),
        (100, 185, 255),
        (255, 130, 75),
        (185, 125, 255),
    )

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

    def _font(self, size: int) -> pygame.font.Font:
        return font_loader().load(size)

    def _load_background(self, filename: str) -> pygame.Surface:
        asset_path = (
            Path(__file__).resolve().parent.parent
            / "assets"
            / filename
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

    def _background_overlay(self, alpha: int) -> pygame.Surface:
        overlay = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, alpha))
        return overlay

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
