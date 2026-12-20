import pygame

from ..base import BaseView


class Setting(BaseView):
    TEXT = (220, 220, 235)
    MUTED = (140, 140, 160)
    SELECTED = (50, 100, 220)

    BACKGROUND_PRESETS: tuple[
        tuple[
            str,
            tuple[int, int, int],
            tuple[int, int, int],
            tuple[int, int, int],
        ],
        ...,
    ] = (
        ("Midnight", (15, 15, 25), (50, 80, 255), (30, 40, 110)),
        ("Ocean", (8, 26, 45), (45, 160, 220), (20, 65, 105)),
        ("Forest", (12, 32, 24), (90, 190, 115), (35, 90, 55)),
        ("Sunset", (38, 20, 30), (245, 120, 70), (115, 45, 65)),
    )

    def __init__(
        self,
        size: tuple[int, int] = (800, 600),
        screen: pygame.Surface | None = None,
        sreen: pygame.Surface | None = None,
        sound_enabled: bool = True,
        background_index: int = 0,
    ) -> None:
        super().__init__(
            size=size,
            screen=screen,
            sreen=sreen,
            caption="Pac-Man - Settings",
        )
        self.title_font = pygame.font.Font(None, 64)
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 28)
        self.sound_enabled = sound_enabled
        self.background_index = background_index % len(
            self.BACKGROUND_PRESETS
        )
        self.options = ("sound", "background", "future", "back")
        self.selected = 0

    def _adjust(self, direction: int = 1) -> None:
        if self.selected == 0:
            self.sound_enabled = not self.sound_enabled
        elif self.selected == 1:
            self.background_index = (
                self.background_index + direction
            ) % len(self.BACKGROUND_PRESETS)

    def _option_label(self, option: str) -> str:
        if option == "sound":
            value = "On" if self.sound_enabled else "Off"
            return f"Sound: {value}"
        if option == "background":
            name = self.BACKGROUND_PRESETS[self.background_index][0]
            return f"Background: {name}"
        if option == "future":
            return "More settings coming soon"
        return "Back"

    def _layout(self) -> tuple[pygame.Rect, list[pygame.Rect]]:
        width, height = self.screen.get_size()
        card_width = min(width, max(240, width - 48), 720)
        card_height = min(height, max(400, height - 48), 520)
        card = pygame.Rect(
            (width - card_width) // 2,
            (height - card_height) // 2,
            card_width,
            card_height,
        )
        rows = [
            pygame.Rect(
                card.left + 28,
                card.top + 125 + index * 74,
                card.width - 56,
                58,
            )
            for index in range(len(self.options))
        ]
        return card, rows

    def draw(self) -> None:
        self.screen.fill(self.BG)
        width = self.screen.get_width()
        card, rows = self._layout()
        pygame.draw.rect(self.screen, (28, 30, 46), card, border_radius=16)
        pygame.draw.rect(
            self.screen,
            (90, 100, 140),
            card,
            width=2,
            border_radius=16,
        )
        title = self.title_font.render("SETTINGS", True, self.TITLE)
        self.screen.blit(
            title,
            title.get_rect(center=(width // 2, card.top + 65)),
        )

        for index, (option, row) in enumerate(zip(self.options, rows)):
            color = (
                self.SELECTED
                if index == self.selected
                else (45, 47, 65)
            )
            if option == "future":
                color = (38, 40, 54)
            pygame.draw.rect(self.screen, color, row, border_radius=8)
            font = self.small_font if option == "future" else self.font
            text_color = self.MUTED if option == "future" else self.TEXT
            label = font.render(self._option_label(option), True, text_color)
            self.screen.blit(
                label,
                label.get_rect(center=row.center),
            )

        pygame.display.flip()

    def run(self) -> tuple[bool, int] | None:
        row_count = len(self.options)
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return None
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return self.sound_enabled, self.background_index
                    if event.key == pygame.K_UP:
                        self.selected = (self.selected - 1) % row_count
                    elif event.key == pygame.K_DOWN:
                        self.selected = (self.selected + 1) % row_count
                    elif event.key == pygame.K_LEFT:
                        self._adjust(-1)
                    elif event.key in (pygame.K_RIGHT, pygame.K_RETURN):
                        if self.selected == 3:
                            return self.sound_enabled, self.background_index
                        self._adjust()
                elif event.type == pygame.MOUSEMOTION:
                    _, rows = self._layout()
                    for index, row in enumerate(rows):
                        if row.collidepoint(event.pos):
                            self.selected = index
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        _, rows = self._layout()
                        for index, row in enumerate(rows):
                            if row.collidepoint(event.pos):
                                self.selected = index
                                if self.selected == 3:
                                    return (
                                        self.sound_enabled,
                                        self.background_index,
                                    )
                                self._adjust()
                                break

            self.draw()
            self.clock.tick(30)
