import json
from functools import lru_cache

from ..views.son import Son, son
from .user_data import existing_data_file, user_data_file


class AudioStore:
    def __init__(self) -> None:
        self.path = user_data_file("audio.json")

    def save(self, sound: Son | None = None) -> None:
        current = sound if sound is not None else son()
        audio = {
            sound_type: {
                "volume": current.volume(sound_type),
                "muted": current.is_muted(sound_type),
            }
            for sound_type in current.SOUND_TYPES
        }
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(
            json.dumps({"audio": audio}, indent=2) + "\n",
            encoding="utf-8",
        )

    def load(self, sound: Son | None = None) -> None:
        read_path = existing_data_file("audio.json")
        if not read_path.exists():
            return

        try:
            saved = json.loads(read_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise ValueError(
                f"Invalid saved audio file: {read_path}"
            ) from error

        if not isinstance(saved, dict):
            raise ValueError(f"Invalid saved audio data in {read_path}")
        audio = saved.get("audio")
        if not isinstance(audio, dict):
            raise ValueError(f"Missing audio settings in {read_path}")

        current = sound if sound is not None else son()
        validated: dict[str, tuple[int, bool]] = {}
        for sound_type in current.SOUND_TYPES:
            settings = audio.get(sound_type)
            if not isinstance(settings, dict):
                raise ValueError(
                    f"Missing {sound_type} settings in {self.path}"
                )
            volume = settings.get("volume")
            muted = settings.get("muted")
            if (
                type(volume) is not int
                or not 1 <= volume <= current.MAX_VOLUME
            ):
                raise ValueError(
                    f"Invalid {sound_type} volume in {read_path}"
                )
            if not isinstance(muted, bool):
                raise ValueError(
                    f"Invalid {sound_type} mute setting in {read_path}"
                )
            validated[sound_type] = (volume, muted)

        for sound_type, (volume, muted) in validated.items():
            current.set_volume(sound_type, volume)
            current.set_muted(sound_type, muted)


@lru_cache(maxsize=1)
def audio_store() -> AudioStore:
    return AudioStore()
