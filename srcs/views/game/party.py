import pygame
from mazegenerator import MazeGenerator

from ..base import load_font
from ..localization import render_text, translate
from ..menu.about import Leaderboard
from ..son import son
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
        self.show_path = False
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
        screen_width, screen_height = self.screen.get_size()
        panel_width = min(screen_width, max(260, screen_width // 3))
        panel_rect = pygame.Rect(0, 0, panel_width, screen_height)
        option_keys = ("resume", "leaderboard", "settings", "quit")
        actions = ("resume", "leaderboard", "setting", "quit")
        button_height = 48
        button_gap = 20
        buttons_height = len(option_keys) * button_height + button_gap
        buttons_top = (screen_height - buttons_height) // 2
        option_rects = [
            pygame.Rect(
                24,
                buttons_top + i * (button_height + button_gap),
                panel_width - 48,
                button_height,
            )
            for i in range(len(option_keys))
        ]
        title_font = load_font(56)
        font = load_font(40)
        selected = 0
        self.draw()
        scale = (max(1, screen_width // 12), max(1, screen_height // 12))
        blurred = pygame.transform.smoothscale(
            pygame.transform.smoothscale(self.screen, scale),
            (screen_width, screen_height),
        )
        tint = pygame.Surface(self.screen.get_size(), pygame.SRCALPHA)
        tint.fill((65, 75, 110, 35))
        panel = pygame.Surface(
            (panel_width, screen_height),
            pygame.SRCALPHA,
        )
        panel.fill((20, 24, 42, 225))

        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "quit"
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_UP:
                        selected = (selected - 1) % len(option_keys)
                        son.play_scroll()
                    elif event.key == pygame.K_DOWN:
                        selected = (selected + 1) % len(option_keys)
                        son.play_scroll()
                    elif event.key == pygame.K_RETURN:
                        son.play_choice()
                        return actions[selected]
                    elif event.key == pygame.K_ESCAPE:
                        son.play_choice()
                        return "resume"
                elif event.type == pygame.MOUSEMOTION:
                    for i, option_rect in enumerate(option_rects):
                        if option_rect.collidepoint(event.pos):
                            selected = i
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:
                        for i, option_rect in enumerate(option_rects):
                            if option_rect.collidepoint(event.pos):
                                son.play_choice()
                                return actions[i]

            self.screen.blit(blurred, (0, 0))
            self.screen.blit(tint, (0, 0))
            self.screen.blit(panel, panel_rect.topleft)
            pygame.draw.rect(
                self.screen,
                0,
                pygame.Rect(panel_width - 2, 0, 2, screen_height),
            )

            title = render_text(
                title_font,
                translate("pause.title"),
                (255, 220, 60),
            )
            self.screen.blit(
                title,
                title.get_rect(center=(panel_width // 2, screen_height // 3)),
            )
            for i, (option_key, option_rect) in enumerate(
                zip(option_keys, option_rects)
            ):
                color = (50, 120, 255) if selected == i else (55, 55, 75)
                pygame.draw.rect(
                    self.screen,
                    color,
                    option_rect,
                    border_radius=8,
                )
                label = render_text(
                    font,
                    translate(f"pause.{option_key}"),
                    (255, 255, 255),
                )
                self.screen.blit(
                    label,
                    label.get_rect(center=option_rect.center),
                )

            pygame.display.flip()
            son.update()
            self.clock.tick(30)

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
                son.stop()
                return action

    def run(self) -> str:
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        if self._pause() == "quit":
                            running = False
                    elif event.key == pygame.K_p:
                        self.show_path = not self.show_path
                    elif event.key == pygame.K_r:
                        self.gen.generate()
            self.draw()
            self.clock.tick(30)
        return "menu"
