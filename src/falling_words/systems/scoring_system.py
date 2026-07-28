"""
Scoring system - handles points, combos, WPM, accuracy.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from falling_words.config import DifficultyProfile
    from falling_words.entities.falling_word import FallingWord


@dataclass(slots=True)
class ScoringSystem:
    """Manages scoring, combos, WPM, accuracy."""
    difficulty_profile: DifficultyProfile

    # Score
    score: int = 0
    high_score: int = 0

    # Combo
    combo: int = 0
    max_combo: int = 0
    combo_multiplier: float = 1.0

    # WPM
    current_wpm: float = 0.0
    peak_wpm: float = 0.0
    _wpm_samples: list[float] = field(default_factory=list)
    _last_word_time: float = 0.0
    _chars_typed: int = 0
    _words_completed: int = 0

    # Accuracy (touch-typing model):
    # - every keystroke counts (including Backspace)
    # - only uncorrected wrong characters count as errors
    # - a typo that is Backspaced before completion is NOT an error
    total_keystrokes: int = 0
    uncorrected_errors: int = 0
    accuracy: float = 1.0

    # Stats
    words_typed: int = 0
    words_missed: int = 0

    def on_word_completed(self, word: FallingWord, time_taken: float) -> int:
        """Called when a word is successfully typed. Returns points earned."""
        word_length = len(word.text)
        self._words_completed += 1
        self._chars_typed += word_length
        self.words_typed += 1

        # Base points
        base_points = word_length * 10

        # Combo bonus
        self.combo += 1
        self.max_combo = max(self.max_combo, self.combo)
        self.combo_multiplier = min(1.0 + self.combo * 0.2, 5.0)

        # Time bonus (faster = more points)
        # Expected time based on current WPM; fall back to base WPM for first word
        ref_wpm = self.current_wpm if self.current_wpm > 0 else self.difficulty_profile.base_wpm
        expected_time = (word_length / 5.0) * (60.0 / max(ref_wpm, 1.0))
        time_ratio = expected_time / max(time_taken, 0.1)
        time_bonus = min(time_ratio, 2.0)  # Cap at 2x

        # Accuracy bonus
        accuracy_bonus = 1.0
        if self.accuracy >= 0.95:
            accuracy_bonus = 1.5

        # Difficulty multiplier
        diff_mult = self.difficulty_profile.score_multiplier

        total_points = int(base_points * self.combo_multiplier * time_bonus * accuracy_bonus * diff_mult)
        self.score += total_points
        self.high_score = max(self.high_score, self.score)

        # Update WPM
        self._update_wpm(time_taken, word_length)

        return total_points

    def on_word_missed(self, word: FallingWord) -> None:
        """Called when a word hits the bottom."""
        self.words_missed += 1
        self.combo = 0
        self.combo_multiplier = 1.0

    def on_char_typed(self, correct: bool) -> None:
        """Record a character keystroke."""
        self.total_keystrokes += 1
        if not correct:
            # Tentative error - will be removed if the user Backspaces it
            self.uncorrected_errors += 1
        self._recalc_accuracy()

    def on_backspace(self, cleared_wrong: bool) -> None:
        """Backspace — navigation. Does not affect accuracy."""

    def _recalc_accuracy(self) -> None:
        """Recalculate accuracy percentage."""
        if self.total_keystrokes > 0:
            self.accuracy = (self.total_keystrokes - self.uncorrected_errors) / self.total_keystrokes
        else:
            self.accuracy = 1.0

    def _update_wpm(self, time_taken: float, word_length: int) -> None:
        """Update WPM calculation."""
        # Standard WPM: (chars / 5) / (time in minutes)
        words = word_length / 5.0
        minutes = time_taken / 60.0
        instant_wpm = words / max(minutes, 1/60.0)

        # Exponential moving average
        alpha = 0.15
        self.current_wpm = self.current_wpm * (1 - alpha) + instant_wpm * alpha
        self.peak_wpm = max(self.peak_wpm, self.current_wpm)

    def get_stats(self) -> dict:
        """Get current stats for display."""
        return {
            "score": self.score,
            "high_score": self.high_score,
            "combo": self.combo,
            "max_combo": self.max_combo,
            "current_wpm": round(self.current_wpm, 1),
            "peak_wpm": round(self.peak_wpm, 1),
            "accuracy": round(self.accuracy * 100, 1),
            "words_typed": self.words_typed,
            "words_missed": self.words_missed,
        }

    def reset(self) -> None:
        """Reset for new game."""
        self.score = 0
        self.combo = 0
        self.max_combo = 0
        self.combo_multiplier = 1.0
        self.current_wpm = 0.0
        self.peak_wpm = 0.0
        self._wpm_samples.clear()
        self._last_word_time = 0.0
        self._chars_typed = 0
        self._words_completed = 0
        self.total_keystrokes = 0
        self.uncorrected_errors = 0
        self.accuracy = 1.0
        self.words_typed = 0
        self.words_missed = 0
