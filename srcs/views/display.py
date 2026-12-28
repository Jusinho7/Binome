from mazegenerator import MazeGenerator

from .game import Party
from ..repositories.save_audio import audio_store
from ..repositories.save_language import language_store
from .menu.home import Home
from .menu.about import Leaderboard
from .game import Setting
from .son import son


class Display:
    def __init__(self, gen: MazeGenerator, cell_size: int = 32,
                 margin: int = 20,
                 highscore_filename: str = "highscores.json") -> None:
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
            highscore_filename=self.highscore_filename,
        )
        party.sound_enabled = self.sound_enabled
        while True:
            son().set_enabled(self.sound_enabled)
            choice = Home(
                size=party.get_size(),
                screen=party.screen,
                highscore_filename=self.highscore_filename,
            ).run()

            if choice == "play":
                son().stop()
                party.run()
                self.sound_enabled = party.sound_enabled
            elif choice == "leaderboard":
                Leaderboard(
                    size=party.get_size(),
                    screen=party.screen,
                    filename=self.highscore_filename,
                ).run()
            elif choice == "setting":
                settings = Setting(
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
