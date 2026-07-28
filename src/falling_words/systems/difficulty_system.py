"""
Difficulty system - manages speed progression and spawn rates.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from falling_words.config import DifficultyProfile


@dataclass(slots=True)
class DifficultySystem:
    """Manages difficulty progression over time."""
    profile: DifficultyProfile
    elapsed_time: float = 0.0

    def update(self, dt: float) -> None:
        """Update elapsed time."""
        self.elapsed_time += dt

    def get_current_wpm(self) -> float:
        """Get current target WPM based on elapsed time."""
        t = min(self.elapsed_time / self.profile.time_to_max_sec, 1.0)
        eased = t ** self.profile.speed_curve_exp
        return self.profile.base_wpm * (1 - eased) + self.profile.max_wpm * eased

    def get_word_speed(self, word_length: int, screen_height: int) -> float:
        """Convert current WPM to pixel velocity for a word."""
        wpm = self.get_current_wpm()
        # Standard: 5 chars = 1 word
        effective_length = max(5, word_length)
        time_per_word = 60.0 / max(wpm, 1.0)
        return screen_height / time_per_word * (effective_length / 5.0)

    def get_spawn_interval(self) -> float:
        """Get current spawn interval in seconds."""
        t = min(self.elapsed_time / self.profile.time_to_max_sec, 1.0)
        eased = t ** self.profile.spawn_curve_exponent
        min_interval, max_interval = self.profile.spawn_interval_range
        return max_interval * (1 - eased) + min_interval * eased

    def get_max_words_on_screen(self) -> int:
        return self.profile.max_words_on_screen

    def get_lives(self) -> int:
        return self.profile.lives

    def get_score_multiplier(self) -> float:
        return self.profile.score_multiplier

    def get_progress(self) -> float:
        """Get progress 0.0 to 1.0 towards max difficulty."""
        return min(self.elapsed_time / self.profile.time_to_max_sec, 1.0)

    def reset(self) -> None:
        self.elapsed_time = 0.0
