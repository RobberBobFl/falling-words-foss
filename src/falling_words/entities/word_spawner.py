"""
Word spawner - manages word pools and spawning logic.
"""

from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from falling_words.assets.loader import AssetLoader
    from falling_words.config import DifficultyProfile, Language
    from falling_words.entities.falling_word import FallingWord
    from falling_words.systems.difficulty_system import DifficultySystem


@dataclass(slots=True)
class WordSpawner:
    """Manages word pools and spawning."""
    asset_loader: AssetLoader
    difficulty_profile: DifficultyProfile
    language: Language
    screen_width: int
    screen_height: int

    # Spawn timing
    spawn_timer: float = 0.0
    next_spawn_interval: float = 2.0

    # Word pool management
    _word_pool: list[str] = field(default_factory=list)
    _used_words: set[str] = field(default_factory=set)
    _pool_refill_threshold: int = 10

    def __post_init__(self) -> None:
        self._refill_pool()

    def _refill_pool(self) -> None:
        """Refill the word pool with unique words."""
        all_words = self.asset_loader.get_word_pool(self.language.value)
        # Filter by length
        filtered = [w for w in all_words if 3 <= len(w) <= 12]
        # Remove recently used
        available = [w for w in filtered if w not in self._used_words]

        if len(available) < self._pool_refill_threshold:
            # Reset used words if pool exhausted
            self._used_words.clear()
            available = filtered

        # Shuffle and take pool size
        random.shuffle(available)
        self._word_pool = available[:50]

    def get_next_word(self) -> str:
        """Get next word from pool, refilling if needed."""
        if not self._word_pool:
            self._refill_pool()

        word = self._word_pool.pop()
        self._used_words.add(word)
        return word

    def update(self, dt: float, difficulty_system: DifficultySystem, active_words: list[FallingWord]) -> FallingWord | None:
        """Update spawn timer, return new word if ready."""
        # Don't spawn if at max capacity
        if len(active_words) >= difficulty_system.get_max_words_on_screen():
            return None

        self.spawn_timer += dt
        self.next_spawn_interval = difficulty_system.get_spawn_interval()

        if self.spawn_timer >= self.next_spawn_interval:
            self.spawn_timer = 0.0
            return self._create_word(difficulty_system)

        return None

    def _create_word(self, difficulty_system: DifficultySystem) -> FallingWord:
        """Create a new falling word."""
        from falling_words.entities.falling_word import FallingWord

        text = self.get_next_word()
        # Random X position with margins
        margin = 80
        x = random.uniform(margin, self.screen_width - margin)
        y = -50  # Start above screen

        # Determine language from word (simple heuristic)
        lang = "ru" if any(ord(c) > 127 for c in text) else "en"

        speed = difficulty_system.get_word_speed(len(text), self.screen_height)

        return FallingWord(
            text=text,
            x=x,
            y=y,
            speed=speed,
            language=lang,
            difficulty_config=difficulty_system.profile,
        )

    def reset(self) -> None:
        """Reset for new game."""
        self.spawn_timer = 0.0
        self._used_words.clear()
        self._refill_pool()

    def set_language(self, language: Language) -> None:
        self.language = language
        self.reset()

    def set_difficulty(self, profile: DifficultyProfile) -> None:
        self.difficulty_profile = profile
        self.reset()
