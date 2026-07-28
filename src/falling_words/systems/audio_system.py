"""
Audio system - manages music and sound effects.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import pygame

if TYPE_CHECKING:
    from falling_words.assets.loader import AssetLoader
    from falling_words.core.settings import Settings


class AudioSystem:
    """Manages all audio playback."""

    def __init__(self, asset_loader: AssetLoader, settings: Settings) -> None:
        self.asset_loader = asset_loader
        self.settings = settings
        self.current_track_index: int = -1
        self.music_playing: bool = False
        self._key_press_toggle: bool = True

        # Set initial volumes
        self.update_volumes()

    def update_volumes(self) -> None:
        """Apply current volume settings."""
        pygame.mixer.music.set_volume(self.settings.music_volume)
        for sfx in self.asset_loader.sfx.values():
            sfx.set_volume(self.settings.sfx_volume)

    def play_sfx(self, name: str) -> None:
        """Play a sound effect."""
        if name in self.asset_loader.sfx:
            # Alternate key press sounds for variety
            if name == "key_press":
                name = "key_press" if self._key_press_toggle else "key_press_alt"
                self._key_press_toggle = not self._key_press_toggle

            self.asset_loader.sfx[name].set_volume(self.settings.sfx_volume)
            self.asset_loader.sfx[name].play()

    def play_music(self) -> None:
        """Start playing music playlist."""
        if not self.asset_loader.music_tracks:
            return

        self.current_track_index = 0
        self._play_current_track()
        self.music_playing = True

    def _play_current_track(self) -> None:
        """Play the current track with looping."""
        if self.current_track_index < len(self.asset_loader.music_tracks):
            track = self.asset_loader.music_tracks[self.current_track_index]
            try:
                pygame.mixer.music.load(track)
                pygame.mixer.music.set_volume(self.settings.music_volume)
                pygame.mixer.music.play(loops=-1)  # -1 = infinite loop
            except Exception:
                pass

    def handle_music_end(self) -> None:
        """Called when music track ends - play next."""
        # Not needed with looping tracks, but keep for playlist support
        pass

    def stop_music(self) -> None:
        """Stop music playback."""
        pygame.mixer.music.stop()
        self.music_playing = False

    def pause_music(self) -> None:
        """Pause music."""
        pygame.mixer.music.pause()

    def resume_music(self) -> None:
        """Resume music."""
        pygame.mixer.music.unpause()

    def set_music_volume(self, volume: float) -> None:
        self.settings.music_volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.settings.music_volume)
        self.settings.save()

    def set_sfx_volume(self, volume: float) -> None:
        self.settings.sfx_volume = max(0.0, min(1.0, volume))
        for sfx in self.asset_loader.sfx.values():
            sfx.set_volume(self.settings.sfx_volume)
        self.settings.save()

    def toggle_music(self) -> bool:
        """Toggle music on/off. Returns new state."""
        if self.music_playing:
            self.stop_music()
        else:
            self.play_music()
        return self.music_playing
