import json
from decimal import Decimal, InvalidOperation
from typing import Any, cast
from functools import lru_cache

from .user_data import existing_data_file


class ScoreRepository:
    def _score_sort_key(
        self,
        score: tuple[str, str],
    ) -> tuple[bool, Decimal]:
        try:
            value = Decimal(score[1].replace(",", "").strip())
        except InvalidOperation:
            return False, Decimal(0)
        if not value.is_finite():
            return False, Decimal(0)
        return True, value

    def load_scores(
        self,
        filename: str,
        limit: int = 10,
    ) -> list[tuple[str, str]]:
        path = existing_data_file(filename)
        try:
            with path.open("r", encoding="utf-8") as file:
                data: Any = json.load(file)
        except (OSError, json.JSONDecodeError):
            return []

        if isinstance(data, dict):
            score_data = cast(dict[str, Any], data)
            data = score_data.get(
                "scores",
                score_data.get(
                    "leaderboard",
                    score_data.get("highscores", []),
                ),
            )
        if not isinstance(data, list):
            return []

        entries = data
        scores: list[tuple[str, str]] = []
        for rank, entry in enumerate(entries, 1):
            if isinstance(entry, dict):
                score_entry = cast(dict[str, Any], entry)
                name = str(score_entry.get("name", f"Player {rank}"))
                score = str(score_entry.get("score", ""))
                scores.append((name, score))
            elif isinstance(entry, (int, float)):
                scores.append((f"Player {rank}", str(entry)))
            elif isinstance(entry, str):
                name, separator, score = entry.rpartition(" - ")
                if separator:
                    scores.append((name, score or "0"))
                else:
                    scores.append((f"Player {rank}", entry))
        scores.sort(key=self._score_sort_key, reverse=True)
        return scores[:limit]


@lru_cache(maxsize=1)
def score_repository() -> ScoreRepository:
    return ScoreRepository()
