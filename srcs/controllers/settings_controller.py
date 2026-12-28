import pygame

from ..repositories.save_audio import audio_store
from ..repositories.save_language import language_store
from ..views.localization import localization
from ..views.settings.screen import Setting
from ..views.son import son


class SettingsController:
    def __init__(
        self,
        size: tuple[int, int],
        screen: pygame.Surface,
        sound_enabled: bool,
        background_index: int = 0,
    ) -> None:
        self.size = size
        self.screen = screen
        self.sound_enabled = sound_enabled
        self.background_index = background_index
        self.sound = son()

    def run(self) -> tuple[bool, int] | None:
        self.sound.set_enabled(self.sound_enabled)
        view = Setting(
            size=self.size,
            screen=self.screen,
            sound_enabled=self.sound_enabled,
            background_index=self.background_index,
            on_adjust_volume=self._adjust_volume,
            on_toggle_mute=self._toggle_mute,
            on_reset_audio=self._reset_audio,
            on_language_selected=self._select_language,
        )
        return view.run()

    def _adjust_volume(self, sound_type: str, direction: int) -> bool:
        current = self.sound.volume(sound_type)
        updated = max(
            1,
            min(self.sound.MAX_VOLUME, current + direction),
        )
        if updated == current:
            return False

        self.sound.set_volume(sound_type, updated)
        audio_store().save(self.sound)
        return True

    def _toggle_mute(self, sound_type: str) -> None:
        self.sound.toggle_mute(sound_type)
        audio_store().save(self.sound)

    def _reset_audio(self) -> None:
        for sound_type in self.sound.SOUND_TYPES:
            self.sound.set_volume(sound_type, self.sound.MAX_VOLUME)
            self.sound.set_muted(sound_type, False)
        audio_store().save(self.sound)

    def _select_language(self, language: str) -> None:
        language_store().save(language)
        localization().set_language(language)
        pygame.display.set_caption(
            localization().translate("settings.title")
        )
