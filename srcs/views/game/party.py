import pygame
from mazegenerator import MazeGenerator

from ..menu.about import Leaderboard
from ..son import son
from .pause import PauseMenu
from .setting_other import Setting


class Party:
    DISPLAY_DPI = 96
    SIDE_PADDING_CM = 5
    SIDE_PADDING_PX = round(SIDE_PADDING_CM * DISPLAY_DPI / 2.54)

    def __init__(self, gen: MazeGenerator, cell_size: int = 32,
                 margin: int = 20,
                 highscore_filename: str = "highscores.json") -> None:
        pygame.init()
        self.gen = gen
        self.cell = cell_size
        self.margin = margin
        self.highscore_filename = highscore_filename
        self.sound_enabled = True
        self.background_index = 0
        self.score = 0
        self.level = 1
        self.elapsed_ms = 0
        self.width = len(gen.maze[0])
        self.height = len(gen.maze)
        self.screen = pygame.display.set_mode((
            self.width * cell_size + 2 * (margin + self.SIDE_PADDING_PX),
            self.height * cell_size + 2 * margin,
        ))
        pygame.display.set_caption("Pac-Man")
        self.clock = pygame.time.Clock()

    def _rect(self, x: int, y: int) -> pygame.Rect:
        return pygame.Rect(
                           self.margin + self.SIDE_PADDING_PX + x * self.cell,
                           self.margin + y * self.cell,
                           self.cell, self.cell)

    def get_size(self) -> tuple[int, int]:
        return self.screen.get_size()

    def draw(self) -> None:
        _, background, wall, forty_two = (
            Setting.BACKGROUND_PRESETS[self.background_index]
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

        pygame.display.flip()

    def pause_menu(self) -> str:
        self.draw()
        return PauseMenu(
            self.screen,
            self.clock,
            score=self.score,
            level=self.level,
            elapsed_seconds=self.elapsed_ms // 1000,
        ).run()

    def _pause(self) -> str:
        while True:
            action = self.pause_menu()
            if action == "leaderboard":
                Leaderboard(
                    size=self.get_size(),
                    screen=self.screen,
                    filename=self.highscore_filename,
                ).run()
            elif action == "setting":
                settings = Setting(
                    size=self.get_size(),
                    screen=self.screen,
                    sound_enabled=self.sound_enabled,
                    background_index=self.background_index,
                ).run()
                pygame.display.set_caption("Pac-Man")
                if settings is None:
                    return "quit"
                self.sound_enabled, self.background_index = settings
            else:
                son().stop()
                return action

    def run(self) -> str:
        pygame.mouse.set_visible(False)
        running = True
        self.elapsed_ms = 0
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self._pause() == "quit":
                            running = False
                    elif event.key == pygame.K_r:
                        self.gen.generate()
            self.draw()
            self.elapsed_ms += self.clock.tick(30)
        return "menu"
