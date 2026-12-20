from mazegenerator import MazeGenerator

from .game import Party
from .menu.home import Home
from .menu.about import Leaderboard
from .game import Setting


class Display:
    def __init__(self, gen: MazeGenerator, cell_size: int = 32,
                 margin: int = 20,
                 highscore_filename: str = "highscores.json") -> None:
        self.gen = gen
        self.cell_size = cell_size
        self.margin = margin
        self.highscore_filename = highscore_filename

    def run(self) -> None:
        party = Party(
            self.gen,
            cell_size=self.cell_size,
            margin=self.margin,
            highscore_filename=self.highscore_filename,
        )
        while True:
            choice = Home(
                size=party.get_size(),
                screen=party.screen,
            ).run()

            if choice == "play":
                party.run()
            elif choice == "leaderboard":
                Leaderboard(
                    size=party.get_size(),
                    screen=party.screen,
                    filename=self.highscore_filename,
                ).run()
            elif choice == "setting":
                Setting(
                    size=party.get_size(),
                    screen=party.screen,
                ).run()
            else:
                break
