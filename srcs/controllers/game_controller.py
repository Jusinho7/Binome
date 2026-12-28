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

    def run(self) -> str:
        pygame.mouse.set_visible(False)
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return "menu"
                if event.type != pygame.KEYDOWN:
                    continue
                if event.key == pygame.K_ESCAPE:
                    if self._pause() != "resume":
                        return "menu"
                elif event.key == pygame.K_r:
                    self.party.gen.generate()

            self.party.draw()
            self.elapsed_ms += self.clock.tick(30)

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
