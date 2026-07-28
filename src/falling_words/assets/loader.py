"""
Asset loading and management.
Handles fonts, sounds, shaders, and word lists.
"""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pygame

from falling_words.config import (
    FONT_JETBRAINS_MONO,
    FONT_PRESS_START_2P,
    FONT_VT323,
    FONTS_DIR,
    SAMPLE_RATE,
    SHADERS_DIR,
    WORD_LISTS_DIR,
    WORDLIST_EN_COMMON,
    WORDLIST_EN_TECH,
    WORDLIST_RU_COMMON,
    WORDLIST_RU_TECH,
)


class AssetLoader:
    """Centralized asset loading and caching."""

    def __init__(self, get_asset_path: Callable[[str], str]) -> None:
        self._get_path = get_asset_path
        self.fonts: dict[str, pygame.font.Font] = {}
        self.word_lists: dict[str, list[str]] = {}
        self.shaders: dict[str, str] = {}
        self.sfx: dict[str, pygame.mixer.Sound] = {}
        self.music_tracks: list[str] = []

    def load_all(self) -> None:
        """Load all game assets."""
        self._load_fonts()
        self._load_word_lists()
        self._load_shaders()
        self._generate_sfx()
        self._find_music_tracks()

    def _load_fonts(self) -> None:
        """Load all fonts with fallbacks."""
        font_dir = Path(self._get_path(FONTS_DIR))

        # Main pixel font (VT323)
        self.fonts["pixel"] = self._load_font(font_dir / FONT_VT323, 32)
        self.fonts["pixel_small"] = self._load_font(font_dir / FONT_VT323, 18)
        self.fonts["pixel_large"] = self._load_font(font_dir / FONT_VT323, 48)

        # Title font (Press Start 2P)
        self.fonts["title"] = self._load_font(font_dir / FONT_PRESS_START_2P, 32)
        self.fonts["title_small"] = self._load_font(font_dir / FONT_PRESS_START_2P, 16)

        # HUD font (JetBrains Mono)
        self.fonts["hud"] = self._load_font(font_dir / FONT_JETBRAINS_MONO, 18)
        self.fonts["hud_small"] = self._load_font(font_dir / FONT_JETBRAINS_MONO, 14)
        self.fonts["hud_large"] = self._load_font(font_dir / FONT_JETBRAINS_MONO, 24)

        # Word font (JetBrains Mono - supports both Latin and Cyrillic)
        self.fonts["word"] = self._load_font(font_dir / FONT_JETBRAINS_MONO, 32)
        self.fonts["word_small"] = self._load_font(font_dir / FONT_JETBRAINS_MONO, 24)

    def _load_font(self, path: Path, size: int) -> pygame.font.Font:
        """Load font with fallback to system font."""
        try:
            if path.exists():
                return pygame.font.Font(str(path), size)
        except Exception:
            pass
        # Fallback to system fonts with Cyrillic support
        for font_name in ["Noto Sans Mono", "Liberation Mono", "DejaVu Sans Mono", "monospace"]:
            try:
                return pygame.font.SysFont(font_name, size, bold=True)
            except Exception:
                continue
        return pygame.font.Font(None, size)

    def _load_word_lists(self) -> None:
        """Load word lists from text files."""
        word_dir = Path(self._get_path(WORD_LISTS_DIR))

        lists = {
            "en_common": WORDLIST_EN_COMMON,
            "en_tech": WORDLIST_EN_TECH,
            "ru_common": WORDLIST_RU_COMMON,
            "ru_tech": WORDLIST_RU_TECH,
        }

        for key, filename in lists.items():
            path = word_dir / filename
            if path.exists():
                with open(path, encoding="utf-8") as f:
                    words = [line.strip().lower() for line in f if line.strip()]
                    self.word_lists[key] = words
            else:
                # Fallback minimal lists
                self.word_lists[key] = self._get_fallback_words(key)

    def _get_fallback_words(self, key: str) -> list[str]:
        """Minimal fallback word lists."""
        fallbacks = {
            "en_common": ["the", "and", "you", "for", "are", "but", "not", "with", "this", "that", "have", "from", "they", "will", "your", "what", "when", "make", "like", "time"],
            "en_tech": ["code", "data", "func", "loop", "array", "class", "debug", "error", "frame", "git", "html", "index", "java", "kernel", "linux", "memory", "node", "object", "python", "query"],
            "ru_common": ["не", "на", "что", "как", "все", "она", "так", "его", "но", "для", "ты", "быть", "этот", "мой", "ваш", "кто", "где", "там", "тут", "нет"],
            "ru_tech": ["код", "данные", "функция", "цикл", "массив", "класс", "ошибка", "фрейм", "гит", "индекс", "ядро", "линукс", "память", "узел", "объект", "питон", "запрос", "сервер", "база", "сеть"],
        }
        return fallbacks.get(key, ["word", "test", "game", "play", "type"])

    def _load_shaders(self) -> None:
        """Load GLSL shader source code."""
        shader_dir = Path(self._get_path(SHADERS_DIR))
        for shader_file in shader_dir.glob("*.glsl"):
            try:
                with open(shader_file) as f:
                    self.shaders[shader_file.stem] = f.read()
            except Exception:
                pass

    def _generate_sfx(self) -> None:
        """Generate procedural sound effects using pygame.sndarray."""
        import numpy as np

        def make_tone(freq: float, duration: float, volume: float = 0.5, wave: str = "square") -> pygame.mixer.Sound:
            """Generate a simple tone."""
            samples = int(SAMPLE_RATE * duration)
            t = np.linspace(0, duration, samples, False)

            if wave == "square":
                wave_data = np.sign(np.sin(2 * np.pi * freq * t))
            elif wave == "saw":
                wave_data = 2 * (freq * t - np.floor(0.5 + freq * t))
            elif wave == "sine":
                wave_data = np.sin(2 * np.pi * freq * t)
            else:
                wave_data = np.sin(2 * np.pi * freq * t)

            # Apply envelope (attack/decay)
            attack = int(0.01 * SAMPLE_RATE)
            decay = int(0.1 * SAMPLE_RATE)
            envelope = np.ones(samples)
            if attack < samples:
                envelope[:attack] = np.linspace(0, 1, attack)
            if decay < samples:
                envelope[-decay:] = np.linspace(1, 0, decay)

            wave_data = wave_data * envelope * volume * 0.5

            # Convert to 16-bit signed integer
            audio_data = np.int16(wave_data * 32767)
            # Make stereo
            stereo_data = np.column_stack((audio_data, audio_data))

            return pygame.sndarray.make_sound(stereo_data)

        def make_arpeggio(freqs: list[float], duration: float, volume: float = 0.5) -> pygame.mixer.Sound:
            """Generate an arpeggio sound."""
            total_samples = int(SAMPLE_RATE * duration)
            per_note = total_samples // len(freqs)
            samples = []

            for freq in freqs:
                t = np.linspace(0, per_note / SAMPLE_RATE, per_note, False)
                wave = np.sign(np.sin(2 * np.pi * freq * t))
                # Quick envelope
                env = np.ones(per_note)
                env[:min(100, per_note)] = np.linspace(0, 1, min(100, per_note))
                env[-min(100, per_note):] = np.linspace(1, 0, min(100, per_note))
                samples.append(wave * env)

            audio = np.concatenate(samples)
            audio = audio * volume * 0.5
            audio_data = np.int16(audio * 32767)
            stereo = np.column_stack((audio_data, audio_data))
            return pygame.sndarray.make_sound(stereo)

        # Generate all SFX
        self.sfx["key_press"] = make_tone(880, 0.03, 0.15, "square")
        self.sfx["key_press_alt"] = make_tone(660, 0.03, 0.12, "square")
        self.sfx["word_complete"] = make_arpeggio([523, 659, 784, 1047], 0.15, 0.4)
        self.sfx["word_missed"] = make_tone(110, 0.3, 0.25, "saw")
        self.sfx["level_up"] = make_arpeggio([523, 659, 784, 1047, 1318], 0.4, 0.5)
        self.sfx["game_over"] = make_tone(880, 0.8, 0.3, "sine")  # Will glide down in playback
        self.sfx["menu_nav"] = make_tone(440, 0.04, 0.1, "square")
        self.sfx["menu_select"] = make_tone(880, 0.06, 0.15, "square")

    def _find_music_tracks(self) -> None:
        """Find music files in assets/audio/music."""
        music_dir = Path(self._get_path("assets/audio/music"))
        if music_dir.exists():
            self.music_tracks = sorted([str(f) for f in music_dir.glob("*.ogg")])
        else:
            self.music_tracks = []

    def get_word_pool(self, language: str) -> list[str]:
        """Get combined word pool for a language."""
        if language == "en":
            return self.word_lists.get("en_common", []) + self.word_lists.get("en_tech", [])
        elif language == "ru":
            return self.word_lists.get("ru_common", []) + self.word_lists.get("ru_tech", [])
        else:  # mixed
            return (self.word_lists.get("en_common", []) + self.word_lists.get("en_tech", []) +
                    self.word_lists.get("ru_common", []) + self.word_lists.get("ru_tech", []))

    def get_font(self, name: str) -> pygame.font.Font:
        """Get font by name with fallback."""
        return self.fonts.get(name, self.fonts.get("pixel", pygame.font.get_default_font()))

    def play_sfx(self, name: str, volume: float = 1.0) -> None:
        """Play a sound effect."""
        if name in self.sfx:
            sound = self.sfx[name]
            sound.set_volume(volume)
            sound.play()

    def get_shader(self, name: str) -> str | None:
        """Get shader source by name."""
        return self.shaders.get(name)
