import pygame
from mazegenerator import MazeGenerator

from ..theme import BACKGROUND_PRESETS


class Party:
    DISPLAY_DPI = 96
    SIDE_PADDING_CM = 5
    SIDE_PADDING_PX = round(SIDE_PADDING_CM * DISPLAY_DPI / 2.54)

    def __init__(self, gen: MazeGenerator, cell_size: int = 32,
                 margin: int = 20) -> None:
        pygame.init()
        self.gen = gen
        self.cell = cell_size
        self.margin = margin
        self.background_index = 0
        self.width = len(gen.maze[0])
        self.height = len(gen.maze)
        self.screen = pygame.display.set_mode((
            self.width * cell_size + 2 * (margin + self.SIDE_PADDING_PX),
            self.height * cell_size + 2 * margin,
        ))
        pygame.display.set_caption("Pac-Man")

    def _rect(self, x: int, y: int) -> pygame.Rect:
        return pygame.Rect(
                           self.margin + self.SIDE_PADDING_PX + x * self.cell,
                           self.margin + y * self.cell,
                           self.cell, self.cell)

    def get_size(self) -> tuple[int, int]:
        return self.screen.get_size()

    def draw(self, player_x: int | None = None,
             player_y: int | None = None) -> None:
        _, background, wall, forty_two = (
            BACKGROUND_PRESETS[self.background_index]
        )
        self.screen.fill(background)
        maze = self.gen.maze

        # Fonds des cellules
        for y in range(self.height):
            for x in range(self.width):
                rect = self._rect(x, y)
                if maze[y][x] == 15:
                    pygame.draw.rect(self.screen, forty_two, rect)

        # Murs
        for y in range(self.height):
            for x in range(self.width):
                r = self._rect(x, y)
                c = maze[y][x]
                if c & 1:
                    pygame.draw.line(self.screen, wall,
                                     r.topleft, r.topright, 3)
                if c & 2:
                    pygame.draw.line(self.screen, wall,
                                     r.topright, r.bottomright, 3)
                if c & 4:
                    pygame.draw.line(self.screen, wall,
                                     r.bottomleft, r.bottomright, 3)
                if c & 8:
                    pygame.draw.line(self.screen, wall,
                                     r.topleft, r.bottomleft, 3)

        if player_x is not None and player_y is not None:
            self.draw_player(player_x, player_y)

        pygame.display.flip()

    def draw_player(self, x: int, y: int) -> None:
        rect = self._rect(x, y)
        pygame.draw.circle(
            self.screen,
            (255, 255, 0),
            rect.center,
            self.cell // 3,
        )
