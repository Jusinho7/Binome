import json
import pygame

from ..base import BaseView


class Leaderboard(BaseView):
    EMPTY = (140, 140, 160)

    def __init__(
        self,
        size: tuple[int, int] = (800, 600),
        screen: pygame.Surface | None = None,
        sreen: pygame.Surface | None = None,
        filename: str = "highscores.json",
    ) -> None:
        super().__init__(
            size=size,
            screen=screen,
            sreen=sreen,
            caption="Pac-Man - Leaverboard"
        )
        self.title_font = pygame.font.Font(None, 72)
        self.font = pygame.font.Font(None, 48)
        self.small_font = pygame.font.Font(None, 36)
        self.filename = filename
        self.scores = self._load_scores()

    def _load_scores(self) -> list[str]:
        try:
            with open(self.filename, "r", encoding="utf-8") as file:
                data = json.load(file)
        except (OSError, json.JSONDecodeError):
            return []

        if isinstance(data, dict):
            data = data.get(
                "scores",
                data.get("leaderboard", data.get("highscores", [])),
            )
        if not isinstance(data, list):
            return []

        scores: list[str] = []
        for entry in data[:10]:
            if isinstance(entry, dict):
                name = entry.get("name", "Player")
                score = entry.get("score", "")
                scores.append(f"{name} - {score}")
            elif isinstance(entry, (int, float)):
                scores.append(str(entry))
            elif isinstance(entry, str):
                scores.append(entry)
        return scores

    def draw(self) -> None:
        self.screen.fill(self.BG)
        h = self.screen.get_height()
        self._draw_text("LEADERBOARD", self.title_font, self.TITLE, h // 5)
        if self.scores:
            start = h // 3
            for i, score in enumerate(self.scores, 1):
                self._draw_text(
                    f"{i}. {score}",
                    self.small_font,
                    self.TEXT,
                    start + i * 42,
                )
        else:
            self._draw_text(
                "No scores yet",
                self.font,
                self.EMPTY,
                h // 2,
            )
        self._draw_text(
            "Press ESC or click to return",
            self.small_font,
            self.TEXT,
            h * 4 // 5,
        )
        pygame.display.flip()

    def run(self) -> str:
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        running = False
            self.draw()
            self.clock.tick(30)
        return "menu"

    def run1(self) -> None:
        self.run()


class About(Leaderboard):
    pass
