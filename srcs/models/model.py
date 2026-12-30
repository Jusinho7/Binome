from pydantic import BaseModel, ConfigDict, Field


class ParseError(ValueError):
    ...


class ConfigFile(BaseModel):
    model_config = ConfigDict(strict=True, validate_assignment=True)

    highscore_filename: str = Field(default="highscores.json", min_length=1)
    level: list[int] = Field(default_factory=list[int])
    width: int = Field(default=15, ge=1)
    height: int = Field(default=15, ge=1)
    lives: int = Field(default=3, ge=1)
    pacgum: int = Field(default=42, ge=1)
    points_per_pacgum: int = Field(default=10, ge=1)
    points_per_super_pacgum: int = Field(default=50, ge=1)
    points_per_ghost: int = Field(default=200, ge=1)
    seed: int = 42
    level_max_time: int = Field(default=90, ge=1)
