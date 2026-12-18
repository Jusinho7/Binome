from mazegenerator import MazeGenerator

from .game import Party
from .menu.home import Home


class Display:
    def __init__(self, gen: MazeGenerator, cell_size: int = 32,
                 margin: int = 20) -> None:
        self.gen = gen
        self.cell_size = cell_size
        self.margin = margin

    def run(self) -> None:
        party = Party(
            self.gen,
            cell_size=self.cell_size,
            margin=self.margin,
        )
        choice = Home(
            size=party.get_size(),
            screen=party.screen,
        ).run()
        if choice == "play":
            party.run()
