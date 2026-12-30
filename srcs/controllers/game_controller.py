import pygame

from ..repositories.save_scores import score_repository
from ..views.game.party import Party
from ..views.game.pause import PauseMenu
from ..views.leaderboard.screen import Leaderboard
from ..views.son import son
from .settings_controller import SettingsController


class GameController:
    def __init__(
        self,
        party: Party,
        highscore_filename: str,
        sound_enabled: bool,
    ) -> None:
        self.party = party
        self.highscore_filename = highscore_filename
        self.sound_enabled = sound_enabled
        self.clock = pygame.time.Clock()
        self.score = 0
        self.level = 1
        self.elapsed_ms = 0
        self.player_y = party.height // 2
        self.player_x = party.width // 2

    def run(self) -> str:
        pygame.mouse.set_visible(False)
        move_interval = 80
        move_timer = 0

        while True:
            dt = self.clock.tick(30)
            self.elapsed_ms += dt
            move_timer -= dt

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "menu"
                if event.type != pygame.KEYDOWN:
                    continue
                if event.key == pygame.K_ESCAPE:
                    action = self._pause()
                    if action == "restart":
                        self._restart()
                    elif action != "resume":
                        return "menu"
                elif event.key == pygame.K_r:
                    self._restart()

            keys = pygame.key.get_pressed()
            if move_timer <= 0:
                if keys[pygame.K_UP]:
                    self._move_player(0, -1, 1)
                elif keys[pygame.K_RIGHT]:
                    self._move_player(1, 0, 2)
                elif keys[pygame.K_DOWN]:
                    self._move_player(0, 1, 4)
                elif keys[pygame.K_LEFT]:
                    self._move_player(-1, 0, 8)
                move_timer = move_interval

            self.party.draw(self.player_x, self.player_y)

    def _restart(self) -> None:
        self.party.gen.generate()
        self.score = 0
        self.level = 1
        self.elapsed_ms = 0
        self.player_x = self.party.width // 2
        self.player_y = self.party.height // 2

    def _pause(self) -> str:
        while True:
            action = PauseMenu(
                self.party.screen,
                self.clock,
                score=self.score,
                level=self.level,
                elapsed_seconds=self.elapsed_ms // 1000,
            ).run()
            if action == "leaderboard":
                self._show_leaderboard()
            elif action == "setting":
                settings = SettingsController(
                    size=self.party.get_size(),
                    screen=self.party.screen,
                    sound_enabled=self.sound_enabled,
                    background_index=self.party.background_index,
                ).run()
                pygame.display.set_caption("Pac-Man")
                if settings is None:
                    return "quit"
                self.sound_enabled, self.party.background_index = settings
                pygame.mouse.set_visible(False)
            elif action == "resume":
                return "resume"
            elif action == "restart":
                return "restart"
            else:
                son().stop()
                return "quit"

    def _show_leaderboard(self) -> None:
        scores = score_repository().load_scores(self.highscore_filename)
        Leaderboard(
            size=self.party.get_size(),
            screen=self.party.screen,
            scores=scores,
        ).run()

    def _move_player(self, dx: int, dy: int, wall_bit: int) -> None:
        maze = self.party.gen.maze
        x, y = self.player_x, self.player_y
        if maze[y][x] & wall_bit:
            return
        nx, ny = x + dx, y + dy
        if 0 <= nx < self.party.width and 0 <= ny < self.party.height:
            self.player_x, self.player_y = nx, ny
