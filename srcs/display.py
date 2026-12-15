import pygame
from mazegenerator import MazeGenerator


class Display:

    BG = (15, 15, 25)
    WALL = (50, 80, 255)
    FORTY_TWO = (30, 40, 110)
    PATH = (255, 220, 60)
    ENTRY = (60, 200, 90)
    EXIT = (220, 60, 60)

    def __init__(self, gen: MazeGenerator, cell_size: int = 32,
                 margin: int = 20) -> None:
        pygame.init()
        self.gen = gen
        self.cell = cell_size
        self.margin = margin
        self.show_path = False
        self.width = len(gen.maze[0])
        self.height = len(gen.maze)
        self.screen = pygame.display.set_mode((
            self.width * cell_size + 2 * margin,
            self.height * cell_size + 2 * margin,
        ))
        pygame.display.set_caption("Pac-Man")
        self.clock = pygame.time.Clock()

    def path_cells(self) -> set[tuple[int, int]]:
        cells: set[tuple[int, int]] = set()
        if not self.gen.shortest_path:
            return cells
        x, y = self.gen.maze_entry
        cells.add((x, y))
        deltas = {"N": (0, -1), "E": (1, 0), "S": (0, 1), "W": (-1, 0)}
        for letter in self.gen.shortest_path:
            dx, dy = deltas[letter]
            x, y = x + dx, y + dy
            cells.add((x, y))
        return cells

    def _rect(self, x: int, y: int) -> pygame.Rect:
        return pygame.Rect(self.margin + x * self.cell,
                           self.margin + y * self.cell,
                           self.cell, self.cell)

    def draw(self) -> None:
        self.screen.fill(self.BG)
        maze = self.gen.maze
        path: set[tuple[int, int]] = (
            self.path_cells() if self.show_path else set()
        )
        entry, exit_ = self.gen.maze_entry, self.gen.maze_exit

        # Fonds des cellules
        for y in range(self.height):
            for x in range(self.width):
                rect = self._rect(x, y)
                if maze[y][x] == 15:
                    pygame.draw.rect(self.screen, self.FORTY_TWO, rect)
                elif (x, y) == entry:
                    pygame.draw.rect(self.screen, self.ENTRY, rect)
                elif (x, y) == exit_:
                    pygame.draw.rect(self.screen, self.EXIT, rect)
                elif (x, y) in path:
                    pygame.draw.rect(self.screen, self.PATH,
                                     rect.inflate(-self.cell // 2,
                                                  -self.cell // 2))

        # Murs
        for y in range(self.height):
            for x in range(self.width):
                r = self._rect(x, y)
                c = maze[y][x]
                if c & 1:
                    pygame.draw.line(self.screen, self.WALL,
                                     r.topleft, r.topright, 3)
                if c & 2:
                    pygame.draw.line(self.screen, self.WALL,
                                     r.topright, r.bottomright, 3)
                if c & 4:
                    pygame.draw.line(self.screen, self.WALL,
                                     r.bottomleft, r.bottomright, 3)
                if c & 8:
                    pygame.draw.line(self.screen, self.WALL,
                                     r.topleft, r.bottomleft, 3)

        pygame.display.flip()

    def run(self) -> None:
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
                    elif event.key == pygame.K_p:
                        self.show_path = not self.show_path
                    elif event.key == pygame.K_r:
                        self.gen.generate()
            self.draw()
            self.clock.tick(30)
        pygame.quit()
