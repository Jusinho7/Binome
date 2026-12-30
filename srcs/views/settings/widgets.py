import pygame

from ..localization import text_renderer
from functools import lru_cache


Color = tuple[int, int, int]


class SettingWidgets:
    def __init__(self) -> None:
        self._glow_cache: dict[
            tuple[int, int, int, int, int], pygame.Surface
        ] = {}

    def mix(self, first: Color, second: Color, amount: float) -> Color:
        amount = max(0.0, min(1.0, amount))
        return (
            int(first[0] + (second[0] - first[0]) * amount),
            int(first[1] + (second[1] - first[1]) * amount),
            int(first[2] + (second[2] - first[2]) * amount),
        )

    def draw_glow(
        self,
        screen: pygame.Surface,
        rect: pygame.Rect,
        radius: int,
        spread: int = 10,
        strength: int = 80,
    ) -> None:
        """Blit a soft halo hugging the outside of a rounded rectangle."""
        key = (rect.width, rect.height, radius, spread, strength)
        halo = self._glow_cache.get(key)
        if halo is None:
            halo = pygame.Surface(
                (rect.width + 2 * spread, rect.height + 2 * spread),
                pygame.SRCALPHA,
            )
            for step in range(spread, 0, -1):
                alpha = int(strength * (1 - step / spread) ** 2)
                ring = pygame.Rect(
                    spread - step,
                    spread - step,
                    rect.width + 2 * step,
                    rect.height + 2 * step,
                )
                pygame.draw.rect(
                    halo,
                    alpha,
                    ring,
                    width=2,
                    border_radius=radius + step,
                )
            self._glow_cache[key] = halo
        screen.blit(halo, (rect.left - spread, rect.top - spread))

    def gradient_text(
        self,
        font: pygame.font.Font,
        text: str,
        top: Color,
        bottom: Color,
    ) -> pygame.Surface:
        mask = text_renderer().render(font, text, (255, 255, 255))
        width, height = mask.get_size()
        gradient = pygame.Surface((width, height), pygame.SRCALPHA)
        for y in range(height):
            color = self.mix(top, bottom, y / max(1, height - 1))
            pygame.draw.line(gradient, (*color, 255), (0, y), (width, y))
        mask.blit(gradient, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        return mask

    def glow_text(
        self,
        text: pygame.Surface,
        color: Color,
        padding: int = 14,
        factor: int = 4,
    ) -> pygame.Surface:
        base = pygame.Surface(
            (text.get_width() + 2 * padding, text.get_height() + 2 * padding),
            pygame.SRCALPHA,
        )
        tinted = text.copy()
        tinted.fill((*color, 255), special_flags=pygame.BLEND_RGBA_MULT)
        base.blit(tinted, (padding, padding))
        small = pygame.transform.smoothscale(
            base,
            (
                max(1, base.get_width() // factor),
                max(1, base.get_height() // factor),
            ),
        )
        return pygame.transform.smoothscale(small, base.get_size())

    def draw_pointer(
        self,
        screen: pygame.Surface,
        midleft: tuple[int, int],
        size: int,
        color: Color,
    ) -> None:
        x, y = midleft
        pygame.draw.polygon(
            screen,
            color,
            [(x, y - size), (x, y + size), (x + size * 3 // 2, y)],
        )

    def draw_toggle(
        self,
        screen: pygame.Surface,
        rect: pygame.Rect,
        enabled: bool,
        accent: Color,
    ) -> None:
        radius = rect.height // 2
        fill = (
            self.mix(accent, (60, 25, 5), 0.35)
            if enabled
            else (48, 44, 56)
        )
        border = accent if enabled else (110, 100, 120)
        pygame.draw.rect(screen, fill, rect, border_radius=radius)
        pygame.draw.rect(screen, border, rect, width=2, border_radius=radius)
        knob = max(3, radius - 4)
        center_x = rect.right - radius if enabled else rect.left + radius
        pygame.draw.circle(
            screen,
            (255, 242, 220) if enabled else (170, 160, 175),
            (center_x, rect.centery),
            knob,
        )

    def draw_theme_swatch(
        self,
        screen: pygame.Surface,
        rect: pygame.Rect,
        background: Color,
        wall: Color,
        accent: Color,
    ) -> None:
        """Draw a diagonal split between the maze background and wall."""
        swatch = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.polygon(
            swatch,
            (*background, 255),
            [(0, 0), (rect.width, 0), (0, rect.height)],
        )
        pygame.draw.polygon(
            swatch,
            (*wall, 255),
            [(rect.width, 0), (rect.width, rect.height), (0, rect.height)],
        )
        mask = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(
            mask,
            (255, 255, 255, 255),
            mask.get_rect(),
            border_radius=6,
        )
        swatch.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
        screen.blit(swatch, rect.topleft)
        pygame.draw.rect(screen, accent, rect, width=2, border_radius=6)

    def key_button_width(
        self,
        key_surface: pygame.Surface,
        label_surface: pygame.Surface,
        height: int,
    ) -> int:
        padding = max(8, height // 3)
        keycap = key_surface.get_width() + max(10, height // 2)
        label = label_surface.get_width()
        return padding + keycap + padding // 2 + label + padding

    def draw_key_button(
        self,
        screen: pygame.Surface,
        rect: pygame.Rect,
        key_surface: pygame.Surface,
        label_surface: pygame.Surface,
        highlighted: bool = False,
    ) -> None:
        pygame.draw.rect(
            screen,
            (255, 170, 70) if highlighted else (100, 72, 74),
            rect,
            width=1,
            border_radius=5,
        )
        padding = max(8, rect.height // 3)
        keycap = pygame.Rect(
            0,
            0,
            key_surface.get_width() + max(10, rect.height // 2),
            rect.height - 12,
        )
        keycap.midleft = (rect.left + padding, rect.centery)
        pygame.draw.rect(
            screen,
            (175, 165, 185),
            keycap,
            width=1,
            border_radius=3,
        )
        screen.blit(key_surface, key_surface.get_rect(center=keycap.center))
        screen.blit(
            label_surface,
            label_surface.get_rect(
                midleft=(keycap.right + padding // 2 + 2, rect.centery)
            ),
        )


@lru_cache(maxsize=1)
def setting_widgets() -> SettingWidgets:
    return SettingWidgets()
