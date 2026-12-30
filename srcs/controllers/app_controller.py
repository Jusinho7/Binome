import pygame
from mazegenerator import MazeGenerator

from ..repositories.save_audio import audio_store
from ..repositories.save_language import language_store
from ..repositories.save_scores import score_repository
from ..views.game.party import Party
from ..views.leaderboard.screen import Leaderboard
from ..views.menu.home import Home
from ..views.son import son
from .game_controller import GameController
from .settings_controller import SettingsController


class AppController:
    def __init__(
        self,
        gen: MazeGenerator,
        cell_size: int = 32,
        margin: int = 20,
        highscore_filename: str = "highscores.json",
    ) -> None:
        self.gen = gen
        self.cell_size = cell_size
        self.margin = margin
        self.highscore_filename = highscore_filename
        self.sound_enabled = True

    def run(self) -> None:
        language_store().load()
        audio_store().load()
        party = Party(
            self.gen,
            cell_size=self.cell_size,
            margin=self.margin,
        )

        while True:
            son().set_enabled(self.sound_enabled)
            top_scores = score_repository().load_scores(
                self.highscore_filename,
                limit=4,
            )
            choice = Home(
                size=party.get_size(),
                screen=party.screen,
                top_scores=top_scores,
            ).run()

            if choice == "play":
                son().stop()
                game = GameController(
                    party,
                    self.highscore_filename,
                    self.sound_enabled,
                )
                game.run()
                self.sound_enabled = game.sound_enabled
            elif choice == "leaderboard":
                scores = score_repository().load_scores(
                    self.highscore_filename
                )
                Leaderboard(
                    size=party.get_size(),
                    screen=party.screen,
                    scores=scores,
                ).run()
            elif choice == "setting":
                settings = SettingsController(
                    size=party.get_size(),
                    screen=party.screen,
                    sound_enabled=self.sound_enabled,
                ).run()
                if settings is None:
                    son().stop()
                    break
                self.sound_enabled, _ = settings
            else:
                son().stop()
                break

        pygame.quit()
