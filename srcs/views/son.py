from io import BytesIO
import math
import random
from pathlib import Path
import struct
import wave
from functools import lru_cache

import pygame


class Son:
    SOUND_TYPES = ("music", "scroll", "choice")
    MAX_VOLUME = 5

    def __init__(self) -> None:
        assets = Path(__file__).resolve().parent.parent / "assets"
        self.tracks = tuple(sorted(assets.glob("son_menu_*.mp3")))
        if not self.tracks:
            raise FileNotFoundError(
                f"No menu music tracks found in {assets}"
            )
        self.enabled = True
        self._last_track: Path | None = None
        self._effects: dict[str, pygame.mixer.Sound] = {}
        self._volumes = {
            sound_type: self.MAX_VOLUME
            for sound_type in self.SOUND_TYPES
        }
        self._muted = {sound_type: False for sound_type in self.SOUND_TYPES}

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled
        if not enabled:
            self.stop()
            if pygame.mixer.get_init():
                pygame.mixer.stop()
        else:
            for sound_type in self.SOUND_TYPES:
                self._apply_volume(sound_type)

    def volume(self, sound_type: str) -> int:
        self._validate_sound_type(sound_type)
        return self._volumes[sound_type]

    def is_muted(self, sound_type: str) -> bool:
        self._validate_sound_type(sound_type)
        return self._muted[sound_type]

    def set_volume(self, sound_type: str, level: int) -> None:
        self._validate_sound_type(sound_type)
        if not 1 <= level <= self.MAX_VOLUME:
            raise ValueError(
                f"Volume level must be between 1 and {self.MAX_VOLUME}"
            )
        self._volumes[sound_type] = level
        self._apply_volume(sound_type)

    def set_muted(self, sound_type: str, muted: bool) -> None:
        self._validate_sound_type(sound_type)
        self._muted[sound_type] = muted
        self._apply_volume(sound_type)

    def toggle_mute(self, sound_type: str) -> None:
        self.set_muted(sound_type, not self.is_muted(sound_type))

    def update(self) -> None:
        if not self.enabled:
            return
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        if pygame.mixer.music.get_busy():
            return

        candidates = [
            track for track in self.tracks if track != self._last_track
        ]
        track = random.choice(candidates or list(self.tracks))
        pygame.mixer.music.load(str(track))
        self._apply_volume("music")
        pygame.mixer.music.play()
        self._last_track = track

    def stop(self) -> None:
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()

    def play_scroll(self) -> None:
        self._play_effect("scroll")

    def play_choice(self) -> None:
        self._play_effect("choice")

    def _play_effect(self, name: str) -> None:
        if not self.enabled:
            return
        if not pygame.mixer.get_init():
            pygame.mixer.init()
        if not self._effects:
            self._effects = {
                "scroll": self._make_effect(((760, 0.045),), 0.18),
                "choice": self._make_effect(
                    ((560, 0.06), (880, 0.085)),
                    0.22,
                ),
            }
            for sound_type in ("scroll", "choice"):
                self._apply_volume(sound_type)
        self._effects[name].play()

    def _apply_volume(self, sound_type: str) -> None:
        if not pygame.mixer.get_init():
            return
        ratio = self._volumes[sound_type] / self.MAX_VOLUME
        if not self.enabled or self._muted[sound_type]:
            ratio = 0.0
        if sound_type == "music":
            pygame.mixer.music.set_volume(0.45 * ratio)
        elif sound_type in self._effects:
            self._effects[sound_type].set_volume(ratio)

    def _validate_sound_type(self, sound_type: str) -> None:
        if sound_type not in self.SOUND_TYPES:
            raise ValueError(f"Unknown sound type: {sound_type}")

    @staticmethod
    def _make_effect(
        notes: tuple[tuple[int, float], ...],
        volume: float,
    ) -> pygame.mixer.Sound:
        sample_rate = 44100
        audio = BytesIO()
        with wave.open(audio, "wb") as wav:
            wav.setnchannels(2)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            for frequency, duration in notes:
                frame_count = int(sample_rate * duration)
                fade_frames = max(1, int(sample_rate * 0.006))
                frames = bytearray()
                for frame in range(frame_count):
                    fade = min(
                        1.0,
                        frame / fade_frames,
                        (frame_count - frame - 1) / fade_frames,
                    )
                    sample = int(
                        32767
                        * volume
                        * fade
                        * math.sin(
                            2 * math.pi * frequency * frame / sample_rate
                        )
                    )
                    frames.extend(struct.pack("<h", sample))
                wav.writeframes(frames)
        return pygame.mixer.Sound(file=BytesIO(audio.getvalue()))


@lru_cache(maxsize=1)
def son() -> Son:
    return Son()
