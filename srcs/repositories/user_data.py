from pathlib import Path

from platformdirs import user_data_path


APP_NAME = "Pacman"


def user_data_file(filename: str) -> Path:
    requested = Path(filename).expanduser()
    if requested.is_absolute():
        return requested
    return Path(user_data_path(APP_NAME, appauthor=False)) / requested


def existing_data_file(filename: str) -> Path:
    requested = Path(filename).expanduser()
    user_file = user_data_file(filename)
    if user_file.exists() or requested.is_absolute():
        return user_file
    return Path(__file__).resolve().parents[2] / requested
